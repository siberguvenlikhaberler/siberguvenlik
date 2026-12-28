"""
Sağlayıcı yedeği (provider fallback) testleri.

Doğrulanan davranış: OpenRouter birincilken TÜM modellerinde başarısız olursa
(kredi bitti / 402 / boş yanıt), aynı istem Google AI Studio (Gemini, ücretsiz
kota) üzerinden tekrar denenir. GEMINI_API_KEY yoksa eski davranış korunur:
çağrı None döner ve Gemini hiç denenmez.
"""
import sys
from pathlib import Path
from unittest.mock import patch, MagicMock

sys.path.insert(0, str(Path(__file__).parent.parent))

import main as main_mod
from src import config as cfg


def _kolektor():
    """__init__ çalıştırmadan sadece _gemini_call_json'ı kullanılabilir bir örnek."""
    cls = main_mod.HaberSistemi
    return cls.__new__(cls)


def _gemini_yanit(text):
    """google-genai generate_content dönüşünü taklit eder."""
    resp = MagicMock()
    cand = MagicMock()
    cand.finish_reason.name = 'STOP'
    resp.candidates = [cand]
    resp.text = text
    return resp


class TestGeminiFallback:

    @patch.object(main_mod, 'genai')
    @patch.object(main_mod._llm, 'generate_json')
    @patch.object(main_mod, 'is_openrouter_active', return_value=True)
    def test_openrouter_basarili_gemini_hic_cagrilmaz(self, _aktif, mock_or, mock_genai):
        mock_or.return_value = {'ok': 1}

        with patch.object(main_mod, 'GEMINI_API_KEY', 'test-key'):
            data = _kolektor()._gemini_call_json('istem', label='t')

        assert data == {'ok': 1}
        mock_genai.Client.assert_not_called()

    @patch('main.time.sleep')
    @patch.object(main_mod, 'genai')
    @patch.object(main_mod._llm, 'generate_json')
    @patch.object(main_mod, 'is_openrouter_active', return_value=True)
    def test_openrouter_coker_gemini_devralir(self, _aktif, mock_or, mock_genai, _sleep):
        """Kredi bitti senaryosu: OpenRouter None → Gemini yanıtı döner."""
        mock_or.return_value = None
        client = MagicMock()
        client.models.generate_content.return_value = _gemini_yanit('{"ok": 2}')
        mock_genai.Client.return_value = client

        with patch.object(main_mod, 'GEMINI_API_KEY', 'test-key'):
            data = _kolektor()._gemini_call_json('istem', label='t')

        assert data == {'ok': 2}
        mock_genai.Client.assert_called_once_with(api_key='test-key')
        # Yedekte ÖNCE yapılandırılmış ilk model denenmeli
        assert (client.models.generate_content.call_args.kwargs['model']
                == cfg.GEMINI_FALLBACK_MODELS[0])

    @patch('main.time.sleep')
    @patch.object(main_mod, 'genai')
    @patch.object(main_mod._llm, 'generate_json')
    @patch.object(main_mod, 'is_openrouter_active', return_value=True)
    def test_gemini_anahtari_yoksa_none(self, _aktif, mock_or, mock_genai, _sleep):
        """Eski davranış korunur: anahtar yoksa Gemini'ye hiç gidilmez."""
        mock_or.return_value = None

        with patch.object(main_mod, 'GEMINI_API_KEY', ''):
            data = _kolektor()._gemini_call_json('istem', label='t')

        assert data is None
        mock_genai.Client.assert_not_called()

    @patch('main.time.sleep')
    @patch.object(main_mod, 'genai')
    @patch.object(main_mod._llm, 'generate_json')
    @patch.object(main_mod, 'is_openrouter_active', return_value=True)
    def test_gemini_yedegi_de_coker(self, _aktif, mock_or, mock_genai, _sleep):
        """Her iki sağlayıcı da başarısız → None; geçici hatada zincir iki tur döner."""
        mock_or.return_value = None
        client = MagicMock()
        client.models.generate_content.side_effect = Exception('ağ hatası')
        mock_genai.Client.return_value = client

        with patch.object(main_mod, 'GEMINI_API_KEY', 'test-key'):
            data = _kolektor()._gemini_call_json('istem', label='t')

        assert data is None
        assert client.models.generate_content.call_count == cfg.GEMINI_TUR * len(
            cfg.GEMINI_FALLBACK_MODELS)

    @patch('main.time.sleep')
    @patch.object(main_mod, 'genai')
    @patch.object(main_mod, 'is_openrouter_active', return_value=False)
    def test_provider_gemini_normal_sira(self, _aktif, mock_genai, _sleep):
        """LLM_PROVIDER=gemini iken GEMINI_MODELS sırası kullanılır."""
        client = MagicMock()
        client.models.generate_content.return_value = _gemini_yanit('{"ok": 3}')
        mock_genai.Client.return_value = client

        with patch.object(main_mod, 'GEMINI_API_KEY', 'test-key'):
            data = _kolektor()._gemini_call_json('istem', label='t')

        assert data == {'ok': 3}
        assert (client.models.generate_content.call_args.kwargs['model']
                == cfg.GEMINI_MODELS[0])


class TestConfigBayragi:

    def test_is_gemini_fallback_active(self):
        f = cfg.is_gemini_fallback_active
        with patch.object(cfg, 'LLM_PROVIDER', 'openrouter'), \
             patch.object(cfg, 'OPENROUTER_API_KEY', 'or-key'):
            with patch.object(cfg, 'GEMINI_API_KEY', 'g-key'):
                assert f() is True
            with patch.object(cfg, 'GEMINI_API_KEY', ''):
                assert f() is False
        # OpenRouter birincil değilse yedek kavramı yoktur
        with patch.object(cfg, 'LLM_PROVIDER', 'gemini'), \
             patch.object(cfg, 'GEMINI_API_KEY', 'g-key'):
            assert f() is False


# ── ÜCRETSİZ KOTA DAVRANIŞI (16-28 Aralık 2026 ölçümü) ──────────────────────

class _ApiHatasi(Exception):
    def __init__(self, code, metin=''):
        super().__init__(f'{code} {metin}')
        self.code = code


GUNLUK = _ApiHatasi(429, "'quotaId': 'GenerateRequestsPerDayPerProjectPerModel-FreeTier'")
DAKIKA = _ApiHatasi(429, "'quotaId': 'GenerateRequestsPerMinutePerProjectPerModel-FreeTier'")


def _zincir(davranis, label='Critique-Denetim', kol=None, cagri=1):
    """davranis: model -> yanıt/istisna listesi (sırayla tüketilir, sonuncusu kalır)."""
    iz, uyku = [], []

    def _uret(model, contents, config):
        iz.append((model, config.max_output_tokens))
        liste = davranis[model]
        y = liste.pop(0) if len(liste) > 1 else liste[0]
        if isinstance(y, Exception):
            raise y
        return y

    client = MagicMock()
    client.models.generate_content.side_effect = _uret
    kol = kol or _kolektor()
    with patch.object(main_mod, 'genai') as g, \
            patch.object(main_mod._llm, 'generate_json', return_value=None), \
            patch.object(main_mod, 'is_openrouter_active', return_value=True), \
            patch.object(main_mod, 'GEMINI_API_KEY', 'k'), \
            patch('main.time.sleep', side_effect=uyku.append):
        g.Client.return_value = client
        for _ in range(cagri):
            veri = kol._gemini_call_json('istem', max_output_tokens=2048, label=label)
    return veri, iz, uyku


def _kesik():
    r = _gemini_yanit('{"ok"')
    r.candidates[0].finish_reason.name = 'MAX_TOKENS'
    return r


GUCLU, *DIGER = cfg.GEMINI_FALLBACK_MODELS


def test_gunluk_kota_modeli_kosu_boyunca_kapatir_ve_beklemez():
    dav = {m: [_gemini_yanit('{"ok": 1}')] for m in DIGER}
    dav[GUCLU] = [GUNLUK]
    veri, iz, uyku = _zincir(dav, cagri=5)
    assert veri == {'ok': 1}
    assert [m for m, _ in iz].count(GUCLU) == 1
    assert uyku == []


def test_dakika_siniri_modeli_kapatmaz():
    dav = {m: [_gemini_yanit('{"ok": 1}')] for m in DIGER}
    dav[GUCLU] = [DAKIKA, _gemini_yanit('{"ok": 2}')]
    veri, iz, _ = _zincir(dav, cagri=2)
    assert veri == {'ok': 2}
    assert [m for m, _ in iz] == [GUCLU, DIGER[0], GUCLU]


def test_kesilme_ayni_modelde_tekrarlanir():
    veri, iz, _ = _zincir({GUCLU: [_kesik(), _gemini_yanit('{"ok": 1}')]})
    assert veri == {'ok': 1}
    assert iz == [(GUCLU, cfg.GEMINI_BUTCE_TABAN),
                  (GUCLU, cfg.GEMINI_BUTCE_TABAN * 2)]


def test_yogunlukta_ikinci_tur_denenir():
    dav = {m: [_ApiHatasi(503), _gemini_yanit('{"ok": 1}')]
           for m in cfg.GEMINI_FALLBACK_MODELS}
    veri, iz, uyku = _zincir(dav)
    assert veri == {'ok': 1}
    assert len(iz) == len(cfg.GEMINI_FALLBACK_MODELS) + 1
    assert uyku == [cfg.GEMINI_TUR_BEKLEME_SN]


def test_iki_zaman_asimindan_sonra_model_kapanir():
    dav = {m: [_gemini_yanit('{"ok": 1}')] for m in DIGER}
    dav[GUCLU] = [_ApiHatasi(504)]
    veri, iz, _ = _zincir(dav, cagri=5)
    assert veri == {'ok': 1}
    assert [m for m, _ in iz].count(GUCLU) == cfg.GEMINI_ASIM_SINIRI


def test_tek_acik_model_zaman_asimiyla_kapatilmaz():
    kol = _kolektor()
    kol._gemini_kapali = {m: 'gunluk_kota' for m in DIGER}
    _zincir({GUCLU: [_ApiHatasi(504)]}, kol=kol, cagri=2)
    assert GUCLU not in kol._gemini_kapali


def test_hafif_gecis_dar_kotayi_harcamaz():
    for etiket in ('P3-B1/2(n=20)', 'MükerrerHakem(12)', 'Başlık-Kısaltma-9'):
        assert GUCLU not in cfg.gemini_yedek_sirasi(etiket)
    for etiket in ('Skorlama-B1/1', 'Critique-Denetim', 'Pass5-KaliteKontrol',
                   'Auditor-ManşetSeçim', 'YayınYönetmeni', 'ManşetSeçimi'):
        assert cfg.gemini_yedek_sirasi(etiket)[0] == GUCLU


def test_calismadigi_olculen_modeller_listede_degil():
    """ListModels'te görünse de 404 veriyorlar (Actions ölçümü, 2026-12-28)."""
    olu = {'gemini-flash-latest', 'gemini-2.5-pro', 'gemini-2.5-flash-lite'}
    assert not olu & set(cfg.GEMINI_FALLBACK_MODELS + cfg.GEMINI_HAFIF_MODELS)


# ── PUANSIZ HABER YENİDEN SORULUR ───────────────────────────────────────────

def _haberler(n):
    return [{'id': i, 'title': f'b{i}', 'source': 'k', 'full_text': 'metin'}
            for i in range(1, n + 1)]


def _satir(i):
    return {'id': i, 'kat': 'veri_ihlali', 'siber': 1, 's': 20, 'e': 10, 'a': 10, 'k': 10}


def _skorla(n, dusen):
    """`dusen(label, idler)` True dönerse o parti yanıtsız kalır."""
    import re
    kol, etiketler = _kolektor(), []

    def _llm(prompt, max_output_tokens=0, label=''):
        idler = [int(x) for x in re.findall(r'=== HABER ID: (\d+) ===', prompt)]
        etiketler.append((label, len(idler)))
        return None if dusen(label, idler) else {'skorlar': [_satir(i) for i in idler]}

    kol._gemini_call_json = _llm
    return kol._score_articles(_haberler(n), ''), etiketler


def test_dusen_skorlama_partisi_kucuk_partilerle_tamamlanir():
    rec, etiketler = _skorla(66, lambda l, i: l == 'Skorlama-B2/2')
    assert len(rec) == 66
    assert [n for _, n in etiketler] == [45, 21, 20, 1]


def test_skorlama_hic_gelmezse_sonsuz_donmez():
    rec, etiketler = _skorla(30, lambda l, i: True)
    assert rec == {}
    assert [n for _, n in etiketler] == [30, 20, 10, 10, 10, 10]


def test_sorunsuz_gunde_ek_cagri_yok():
    _, etiketler = _skorla(66, lambda l, i: False)
    assert len(etiketler) == 2


# ── BAŞLIKSIZ İÇERİK ─────────────────────────────────────────────────────────

def _isle(yanitlar):
    kol, icerik = _kolektor(), {}
    kol._gemini_call_json = lambda *a, **k: yanitlar.pop(0)
    haber = {i: {'id': i, 'title': f't{i}', 'source': 'k', 'art_date': '',
                 'link': '', 'full_text': 'x'} for i in (1, 2)}
    kol._process_batch_with_split([1, 2], haber, icerik)
    return icerik


def _icerik(i, baslik):
    return {str(i): {'tr_title': baslik, 'paragraph': f'Paragraf {i}.'}}


def test_basliksiz_icerik_bir_kez_daha_sorulur():
    c = _isle([{**_icerik(1, 'Bir'), **_icerik(2, '')}, _icerik(2, 'İki')])
    assert (c[1]['tr_title'], c[2]['tr_title']) == ('Bir', 'İki')


def test_baslik_yine_gelmezse_paragraf_korunur():
    c = _isle([{**_icerik(1, 'Bir'), **_icerik(2, '')}, None])
    assert c[2]['paragraph'] == 'Paragraf 2.'
