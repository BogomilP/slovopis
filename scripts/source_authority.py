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
