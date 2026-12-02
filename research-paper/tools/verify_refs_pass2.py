"""Second verification pass for references not matched in pass 1: Crossref with author hint, DataCite for arXiv
DOIs (the arXiv API refused requests), and OpenAlex for conference/JMLR papers. Updates verified_refs.json."""
import json, os, sys, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(__file__))
from verify_refs import CANDIDATES, sim, get, crossref
P = os.path.join(os.path.dirname(__file__), 'verified_refs.json')
data = json.load(open(P))
HINT = {'mnih2015': 'Mnih', 'gronauer2022': 'Gronauer', 'hayes2022': 'Hayes', 'garcia2015': 'Garcia',
        'ng1999': 'Ng', 'henderson2018': 'Henderson'}

def datacite(aid):
    js = json.loads(get('https://api.datacite.org/dois/10.48550/arxiv.' + aid))['data']['attributes']
    return {'source': 'datacite-arxiv', 'title': js['titles'][0]['title'], 'year': js['publicationYear'],
            'authors': [c.get('name') for c in js['creators']], 'arxiv': aid}

def openalex(title):
    js = json.loads(get('https://api.openalex.org/works?per-page=5&search=' + urllib.parse.quote(title)))
    for it in js['results']:
        if it.get('title') and sim(it['title'], title) > 0.9:
            loc = (it.get('primary_location') or {}).get('source') or {}
            return {'source': 'openalex', 'title': it['title'], 'year': it['publication_year'],
                    'venue': loc.get('display_name'), 'doi': it.get('doi'),
                    'authors': [a['author']['display_name'] for a in it['authorships']],
                    'biblio': it.get('biblio')}
    return None

for k, rec in data.items():
    if rec['verified']: continue
    title, yr, aid = CANDIDATES[k]
    if k in HINT:
        try: rec['crossref'] = crossref(title + ' ' + HINT[k])
        except Exception as e: rec['crossref_error2'] = str(e)
    if aid and not rec.get('crossref'):
        try: rec['arxiv'] = datacite(aid)
        except Exception as e: rec['datacite_error'] = str(e)
    try: rec['openalex'] = openalex(title)
    except Exception as e: rec['openalex_error'] = str(e)
    rec['verified'] = bool(rec.get('crossref') or rec.get('arxiv') or rec.get('openalex'))
    print(k, rec['verified'], file=sys.stderr)
json.dump(data, open(P, 'w'), indent=1, ensure_ascii=False)
