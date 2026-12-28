"""
Ücretsiz yedek (Google AI Studio) model ölçümü — yalnızca OKUR.

NEDEN: ListModels'te görünen model çalışmıyor olabilir (gemini-2.5-pro 404,
gemini-flash-latest 404 — ikisi de ölçüldü). Yedek sırası bu yüzden tahminle
değil, GERÇEK skorlama istemiyle ölçülerek seçilir. Üretimin 45'lik ilk
partisi yeniden kurulur (kaynak_govde + skorlama_log) ve her modelin yanıtı,
o gün üretimin yazdığı kategori/puanla karşılaştırılır.

Maliyet: model × düşünme düzeyi başına 1 ücretsiz istek. Modeller paralel
koşar (her modelin kotası ayrıdır).

    python scripts/yedek_model_olc.py --gun 2026-12-15
"""
import argparse
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)

ADAYLAR = ('gemini-3.8-flash', 'gemini-3.7-flash', 'gemini-3.6-flash',
           'gemini-3.5-flash', 'gemini-2.5-flash', 'gemini-3.5-flash-lite',
           'gemini-3.1-flash-lite', 'gemini-2.5-flash-lite')


def _satirlar(ad, gun):
    with open(os.path.join(KOK, 'data', ad), encoding='utf-8') as f:
        return {r['id']: r for r in map(json.loads, f) if r['tarih'] == gun}


def istem_kur(gun, adet):
    from src.config import get_scoring_prompt
    ref, govde = _satirlar('skorlama_log.jsonl', gun), _satirlar('kaynak_govde.jsonl', gun)
    idler = sorted(set(ref) & set(govde))[:adet]
    brief = [f"=== HABER ID: {i} ===\nKaynak: {ref[i]['kaynak']}\n"
             f"Başlık: {ref[i]['baslik']}\n"
             f"Özet: {' '.join((govde[i]['govde'] or '').split()[:120])}\n"
             for i in idler]
    return get_scoring_prompt('\n'.join(brief)), {i: ref[i] for i in idler}


def olc(model, duzey, istem, ref):
    from google import genai
    from google.genai import types
    import main
    sistem = main.HaberSistemi.__new__(main.HaberSistemi)
    dusunme = types.ThinkingConfig(thinking_level=duzey) if duzey else None
    t0 = time.time()
    try:
        client = genai.Client(api_key=os.environ['GEMINI_API_KEY'])
        r = client.models.generate_content(
            model=model, contents=istem,
            config=types.GenerateContentConfig(
                max_output_tokens=32768, temperature=0.3, thinking_config=dusunme,
                http_options=types.HttpOptions(timeout=180_000)))
        sure = time.time() - t0
        u = r.usage_metadata
        fr = r.candidates[0].finish_reason.name if r.candidates else '?'
        veri = main._extract_json_from_text(r.text or '')
        kayit = {}
        for s in veri.get('skorlar', []):
            if int(s.get('id', -1)) in ref:
                kayit[int(s['id'])] = sistem._normalize_record(s)
        ortak = list(kayit)
        kat = sum(kayit[i]['kat'] == ref[i]['kat'] for i in ortak)
        fark = [abs(kayit[i]['toplam'] - ref[i]['toplam']) for i in ortak]
        ust = lambda d: set(sorted(ref, key=lambda i: -d.get(i, {'toplam': 0})['toplam'])[:10])
        return (f"OK  {sure:5.0f} sn | {fr} | {len(ortak)}/{len(ref)} haber | "
                f"kategori %{100 * kat / max(1, len(ortak)):.0f} | "
                f"puan MAE {sum(fark) / max(1, len(fark)):.1f} | "
                f"ilk-10 örtüşme {len(ust(kayit) & ust(ref))}/10 | "
                f"düşünme {u.thoughts_token_count} çıktı {u.candidates_token_count}")
    except Exception as e:                                    # noqa: BLE001
        q = re.search(r"'quotaId': '([^']+)'.*?'quotaValue': '([^']+)'", str(e))
        return (f"HATA {time.time() - t0:4.0f} sn | {type(e).__name__}: {str(e)[:140]}"
                + (f" | {q[1]}={q[2]}" if q else ''))


def main_():
    ap = argparse.ArgumentParser()
    ap.add_argument('--gun', default='2026-12-15')
    ap.add_argument('--adet', type=int, default=45)
    ap.add_argument('--modeller', default=','.join(ADAYLAR))
    a = ap.parse_args()
    istem, ref = istem_kur(a.gun, a.adet)
    print(f"{a.gun}: {len(ref)} haber, istem {len(istem)} karakter")
    if not ref:
        print('❌ Bu gün için gövde/skor kaydı yok.')
        return 1
    if not os.getenv('GEMINI_API_KEY'):
        print('❌ GEMINI_API_KEY yok — ölçüm yapılamaz, sonuç UYDURULMAZ.')
        return 2
    isler = [(m, d) for m in a.modeller.split(',') for d in ('low', None)]
    with ThreadPoolExecutor(8) as ex:
        sonuc = list(ex.map(lambda x: olc(*x, istem, ref), isler))
    for (m, d), s in zip(isler, sonuc):
        print(f"{m:24s} {d or 'varsayılan':10s} {s}")
    return 0


if __name__ == '__main__':
    sys.exit(main_())
