"""Conservative source-location families, not proof of normative authority.

Classification is descriptive of the primary source URL. It does not fetch,
validate content or determine whether a cited rule applies to the user's text.
"""
import re

_LOCATOR=re.compile(r'https://(beron\.mon\.bg|ibl\.bas\.bg|dv\.parliament\.bg)(/[^?#]*)?(?:\?[^#]*)?(?:#[^\n]*)?\Z')
_SECTION=re.compile(r'/rechnik/([0-9]+)/?\Z')
_UNSAFE_PATH=re.compile(r'/(?:\.|\.\.)(?:/|$)|%(?:2e|2f|5c|25)|%(?![0-9a-f]{2})',re.I)
_STATE_ACT='https://dv.parliament.bg/DVWeb/showMaterialDV.jsp?idMat=16943'

def source_family(url):
    """Classify an exact HTTPS host/path; never infer authority from host."""
    if not isinstance(url,str) or not url or re.search(r'[\x00-\x20\x7f\\]',url):
        return 'unclassified'
    # Only the reviewed technical standard, not a general trusted hostname.
    if url=='https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf':
        return 'bipm_si_quantity_standard'
    # Reviewed exact published scholarly locator; not a generally trusted host.
    if url=='https://www.balgarskiezik.eu/4-2019/10-Ez-kultura_BG_str.%20169-171.pdf#page=2':
        return 'ibe_bulgarian_language_journal_research'
    # Independently reviewed exact locators only; no host-wide classification.
    reviewed_exact = {
        "https://www.slav.uni-sofia.bg/grammar/morf30.html": "su_practical_grammar_descriptive",
        "https://commission.europa.eu/document/download/468ff0a1-eb68-4d61-8bc1-c40bdff61ade_bg?filename=Bulgarian+Style+guide_0.pdf#page=31": "ec_dgt_bg_translation_style_guide",
        "https://www.balgarskiezik.eu/p-2015/BE-PRILOZHENIE-2015.pdf#page=158": "ibe_bulgarian_language_journal_research",
        "https://www.balgarskiezik.eu/4-2019/5-KUNEVA_PASKALEV_BG_str.%20104-112.pdf#page=3": "ibe_bulgarian_language_journal_research",
        "https://www.balgarskiezik.eu/4-2019/5-KUNEVA_PASKALEV_BG_str.%20104-112.pdf#page=5": "ibe_bulgarian_language_journal_research",
        "https://www.balgarskiezik.eu/4-2019/5-KUNEVA_PASKALEV_BG_str.%20104-112.pdf#page=7": "ibe_bulgarian_language_journal_research",
        "https://www.balgarskiezik.eu/4-2019/6-MILEN%20TOMOV_BG_str.%20113-123.pdf#page=4": "ibe_bulgarian_language_journal_research",
        "https://www.balgarskiezik.eu/4-2019/6-MILEN%20TOMOV_BG_str.%20113-123.pdf#page=7": "ibe_bulgarian_language_journal_research",
        "https://www.balgarskiezik.eu/4-2019/3-CHARALOZOVA_BG_str.%2063-79.pdf#page=3": "ibe_bulgarian_language_journal_research",
        "https://www.balgarskiezik.eu/4-2019/4-TANYA_BG_str.%2080-103.pdf#page=11": "ibe_bulgarian_language_journal_research",
        "https://www.balgarskiezik.eu/4-2019/4-TANYA_BG_str.%2080-103.pdf#page=13": "ibe_bulgarian_language_journal_research",
        "https://slav.uni-sofia.bg/grammar/morf32.html": "su_practical_grammar_descriptive",
        "https://slav.uni-sofia.bg/grammar/morf30.html": "su_practical_grammar_descriptive",
        "https://bgrech.eu/archiv-bg/godina-2019-xxv/broy-2-3-2019/osobenosti-na-slovoreda-pri-glagolnite-klitiki-v-mezdinnia-bulgarski-ezik": "bulgarian_rech_journal_research",
        "https://www.slav.uni-sofia.bg/grammar/morf16.html": "su_practical_grammar_descriptive",
        "https://www.balgarskiezik.eu/p-2026/0_0_4_ILIYANA%20KRAPOVA_69-91_BG.pdf#page=8": "ibe_bulgarian_language_journal_research",
        "https://www.balgarskiezik.eu/p-2025/0_0_19_TATYANA%20ALEXANDROVA_283-297_BG.pdf#page=8": "ibe_bulgarian_language_journal_research",
        "https://slav.uni-sofia.bg/grammar/morf22.html": "su_practical_grammar_descriptive",
        "https://www.balgarskiezik.eu/p-2025/0_0_19_TATYANA%20ALEXANDROVA_283-297_BG.pdf#page=9": "ibe_bulgarian_language_journal_research",
        "https://www.balgarskiezik.eu/p-2025/0_0_19_TATYANA%20ALEXANDROVA_283-297_BG.pdf#page=10": "ibe_bulgarian_language_journal_research",
        "https://slav.uni-sofia.bg/grammar/morf31.html": "su_practical_grammar_descriptive",
        "https://slav.uni-sofia.bg/grammar/morf26.html": "su_practical_grammar_descriptive",
        "https://slav.uni-sofia.bg/grammar/synt4.html": "su_practical_grammar_descriptive",
        "https://azbuki.bg/wp-content/uploads/2025/10/gramar_bg_italy_web.pdf#page=71": "azbuki_bulgarian_grammar_teaching",
        "https://slav.uni-sofia.bg/grammar/synt16.html": "su_practical_grammar_descriptive",
        "https://slav.uni-sofia.bg/wp-content/uploads/2024/06/Stilian_Stoychev_Za_Sinkretizma.pdf#page=13": "su_contrastive_linguistics_research",
        "https://slav.uni-sofia.bg/grammar/synt13.html": "su_practical_grammar_descriptive",
        "https://www.balgarskiezik.eu/1-2024/0_10_EZIKOVA%20KULTURA_str._111-113_BG.pdf#page=2": "ibe_bulgarian_language_journal_research",
    }
    if url in reviewed_exact:
        return reviewed_exact[url]
    m=_LOCATOR.fullmatch(url)
    if not m:return 'unclassified'
    host,path=m.group(1),m.group(2) or '/'
    if _UNSAFE_PATH.search(path):return 'unclassified'
    if host=='dv.parliament.bg':
        return 'state_transliteration_act' if url==_STATE_ACT else 'unclassified'
    if host=='beron.mon.bg':
        s=_SECTION.fullmatch(path)
        if s:return 'beron_preface' if s.group(1)=='0' else 'beron_codified_reference'
        if path.startswith('/leksema/'):return 'beron_lexical_reference'
        return 'beron_project_reference'
    if path.startswith('/ezikovispravki/'):return 'ibe_consultation'
    if path.startswith('/pishi_pravilno/'):return 'ibe_explainer'
    if path.startswith('/rbe/'):return 'ibe_lexical_reference'
    return 'ibe_research_or_other'
