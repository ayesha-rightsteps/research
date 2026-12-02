"""Verify candidate references online (Crossref first, then arXiv/Semantic Scholar) and print the metadata found.
Run: sandbox/venv/bin/python3 research-paper/tools/verify_refs.py > research-paper/tools/verified_refs.json"""
import json, re, sys, time, urllib.parse, urllib.request
from difflib import SequenceMatcher

CANDIDATES = {  # key: (title, expected year, arXiv id or None)
 'hayat2016': ('Survey on Unmanned Aerial Vehicle Networks for Civil Applications: A Communications Viewpoint', 2016, None),
 'chung2018': ('A Survey on Aerial Swarm Robotics', 2018, None),
 'kuhn1955': ('The Hungarian method for the assignment problem', 1955, None),
 'gerkey2004': ('A Formal Analysis and Taxonomy of Task Allocation in Multi-Robot Systems', 2004, None),
 'choi2009': ('Consensus-Based Decentralized Auctions for Robust Task Allocation', 2009, None),
 'fiorini1998': ('Motion Planning in Dynamic Environments Using Velocity Obstacles', 1998, None),
 'kuchar2000': ('A review of conflict detection and resolution modeling methods', 2000, None),
 'oliehoek2016': ('A Concise Introduction to Decentralized POMDPs', 2016, None),
 'bernstein2002': ('The Complexity of Decentralized Control of Markov Decision Processes', 2002, None),
 'mnih2015': ('Human-level control through deep reinforcement learning', 2015, None),
 'lowe2017': ('Multi-Agent Actor-Critic for Mixed Cooperative-Competitive Environments', 2017, '1706.02275'),
 'yu2022': ('The Surprising Effectiveness of PPO in Cooperative, Multi-Agent Games', 2022, '2103.01955'),
 'dewitt2020': ('Is Independent Learning All You Need in the StarCraft Multi-Agent Challenge?', 2020, '2011.09533'),
 'schulman2017': ('Proximal Policy Optimization Algorithms', 2017, '1707.06347'),
 'schulman2016': ('High-Dimensional Continuous Control Using Generalized Advantage Estimation', 2016, '1506.02438'),
 'kingma2015': ('Adam: A Method for Stochastic Optimization', 2015, '1412.6980'),
 'velickovic2018': ('Graph Attention Networks', 2018, '1710.10903'),
 'cho2014': ('Learning Phrase Representations using RNN Encoder-Decoder for Statistical Machine Translation', 2014, '1406.1078'),
 'gronauer2022': ('Multi-agent deep reinforcement learning: a survey', 2022, None),
 'roijers2013': ('A Survey of Multi-Objective Sequential Decision-Making', 2013, '1402.0590'),
 'hayes2022': ('A practical guide to multi-objective reinforcement learning and planning', 2022, None),
 'abels2019': ('Dynamic Weights in Multi-Objective Deep Reinforcement Learning', 2019, '1809.07803'),
 'altman1999': ('Constrained Markov Decision Processes', 1999, None),
 'achiam2017': ('Constrained Policy Optimization', 2017, '1705.10528'),
 'garcia2015': ('A Comprehensive Survey on Safe Reinforcement Learning', 2015, None),
 'ng1999': ('Policy invariance under reward transformations: Theory and application to reward shaping', 1999, None),
 'henderson2018': ('Deep Reinforcement Learning That Matters', 2018, '1709.06560'),
 'agarwal2021': ('Deep Reinforcement Learning at the Edge of the Statistical Precipice', 2021, '2108.13264'),
 'chen2017': ('Decentralized non-communicating multiagent collision avoidance with deep reinforcement learning', 2017, None),
 'long2018': ('Towards Optimally Decentralized Multi-Robot Collision Avoidance via Deep Reinforcement Learning', 2018, None),
 'welch1947': ("The generalization of 'Student's' problem when several different population variances are involved", 1947, None),
 'govinda2025': ('A Survey on Deep Reinforcement Learning Applications in Autonomous Systems: Applications, Open Challenges, and Future Directions', 2025, None),
 'tang2024': ('Dynamic Scene Path Planning of UAVs Based on Deep Reinforcement Learning', 2024, None),
 'jarray2025': ('Dynamic reward-based deep reinforcement learning algorithm for UAV path planning in large-scale environments', 2025, None),
 'zhang2025': ('Large-scale UAV swarm path planning based on mean-field reinforcement learning', 2025, None),
 'kong2024': ('Multi-UAV simultaneous target assignment and path planning based on deep reinforcement learning in dynamic multiple obstacles environments', 2024, None),
 'poudel2026': ('MAML-integrated multi-agent reinforcement learning for adaptive coalition-based UAV coordination in disaster scenarios', 2026, None),
 'xu2026': ('Scalable UAV Multi-Hop Networking via Multi-Agent Reinforcement Learning with Large Language Models', 2025, '2505.08448'),
 'wang2025rally': ('RALLY: Role-Adaptive LLM-Driven Yoked Navigation for Agentic UAV Swarms', 2025, None),
 'rezaee2026': ('Efficient multi-agent deep reinforcement learning algorithm for multi UAV collision avoidance', 2026, None),
 'sheng2026': ('Dynamic Target Assignment and Cooperative Decision-Making for UAV Swarms Based on Multi-Agent Reinforcement Learning', 2026, None),
 'shen2026': ('Deep reinforcement learning-based adaptive collision avoidance method for UAV in joint operational airspace', 2026, None),
 'yan2025': ('Multi-Agent Reinforcement Learning With Spatial-Temporal Attention for Flocking With Collision Avoidance of a Scalable Fixed-Wing UAV Fleet', 2025, None),
}

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'thesis-ref-check/1.0 (mailto:none)'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode()

def norm(s): return re.sub(r'[^a-z0-9 ]', '', s.lower())
def sim(a, b): return SequenceMatcher(None, norm(a), norm(b)).ratio()

def crossref(title):
    q = urllib.parse.quote(title)
    js = json.loads(get('https://api.crossref.org/works?rows=5&query.bibliographic=' + q))
    best = None
    for it in js['message']['items']:
        t = (it.get('title') or [''])[0]
        s = sim(t, title)
        if best is None or s > best[0]: best = (s, it)
    if best and best[0] > 0.9:
        it = best[1]
        yr = (it.get('published-print') or it.get('published-online') or it.get('issued'))['date-parts'][0][0]
        return {'source': 'crossref', 'match': round(best[0], 3), 'title': it['title'][0], 'type': it.get('type'),
                'authors': [(a.get('given', ''), a.get('family', a.get('name', ''))) for a in it.get('author', [])],
                'year': yr, 'container': (it.get('container-title') or [''])[0], 'volume': it.get('volume'),
                'issue': it.get('issue'), 'pages': it.get('page'), 'article': it.get('article-number'),
                'doi': it.get('DOI'), 'publisher': it.get('publisher')}
    return None

def arxiv(aid):
    xml = get('http://export.arxiv.org/api/query?id_list=' + aid)
    t = re.search(r'<entry>.*?<title>(.*?)</title>', xml, re.S).group(1)
    authors = re.findall(r'<name>(.*?)</name>', xml)
    yr = re.search(r'<published>(\d{4})', xml).group(1)
    return {'source': 'arxiv', 'title': ' '.join(t.split()), 'authors': authors, 'year': int(yr), 'arxiv': aid}

def s2(title):
    q = urllib.parse.quote(title)
    js = json.loads(get('https://api.semanticscholar.org/graph/v1/paper/search?limit=3&fields=title,year,venue,authors,externalIds,publicationVenue&query=' + q))
    for it in js.get('data', []):
        if sim(it['title'], title) > 0.9:
            return {'source': 'semanticscholar', 'title': it['title'], 'year': it['year'], 'venue': it['venue'],
                    'authors': [a['name'] for a in it['authors']], 'ids': it.get('externalIds')}
    return None

if __name__ == '__main__':
    out = {}
    for k, (title, yr, aid) in CANDIDATES.items():
        rec = {'expected_year': yr}
        try: rec['crossref'] = crossref(title)
        except Exception as e: rec['crossref_error'] = str(e)
        if aid:
            try: rec['arxiv'] = arxiv(aid)
            except Exception as e: rec['arxiv_error'] = str(e)
        if not rec.get('crossref') and not rec.get('arxiv'):
            try: time.sleep(1.5); rec['s2'] = s2(title)
            except Exception as e: rec['s2_error'] = str(e)
        rec['verified'] = bool(rec.get('crossref') or rec.get('arxiv') or rec.get('s2'))
        out[k] = rec
        print(k, rec['verified'], file=sys.stderr)
    print(json.dumps(out, indent=1, ensure_ascii=False))
