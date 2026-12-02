# Thesis v6 Review Report

**Thesis:** Multi-Agent Proximal Policy Optimization for Joint Dynamic Target Assignment and Collision Avoidance in UAV Systems
**File reviewed:** `thesis/output/Thesis_v6.docx` (Word save of 2 December 2026, 18:22, with the Chapter 4 restore applied)
**Review date:** 2 December 2026
**Reviewer role:** experienced thesis writer and examiner (pre-submission check)

Is review mein file ko change nahin kiya gaya. Har point ke saath likha hai ke ghalti kahan hai aur sahi text kya hona chahiye.

---

## 1. Overall verdict

**Thesis sahi hai, ghalat nahin.** Research ki bunyaad mazboot hai aur result honestly report kiye gaye hain. Ek examiner ki nazar se is thesis ki khoobiyan ye hain:

| Pehlu | Faisla |
|---|---|
| Research problem aur objectives | Synopsis ke mutabiq hain. Teeno objectives ka jawab Chapter 4 aur 5 mein milta hai |
| Method ka design | Saaf aur justify kiya hua hai. Synopsis se jo deviations hain, wo Table 3.6 mein wajah ke saath likhe hain |
| Experiments | Bohat strong hain: 9 methods, 10 seeds, same 200 episodes, aur primary hypothesis pehle se fix thi |
| Statistics | Sahi hain: 95% confidence intervals, Welch test, aur "not significant" results ko bhi honestly likha gaya hai |
| Discussion aur limitations | Imaandaar hain. Thesis apna claim bara nahin karti ("modest but consistent") |
| Writing | Academic hai, lekin kuch typing ghaltiyan, adhoore jumle aur front matter ke placeholders abhi baaqi hain |

**Khulasa:** content mein koi bari ghalti nahin hai. Submission se pehle sirf **chhoti lekin zaroori** cheezen theek karni hain, khaas taur par front matter, abstract ka ek jumla, Chapter 1 ke kuch jumle aur reference numbering. Neeche sab tarteeb se likha hai.

Priority ka matlab:
- **A (lazmi):** submit karne se pehle zaroor theek karein. Examiner foran pakar lega.
- **B (behtar hoga):** theek karne se thesis zyada professional lagegi.
- **C (optional):** aap ki marzi.

---

## 2. A: Lazmi theek karein (must fix)

### A1. Front matter mein placeholders abhi bhi likhe hain
Ye text abhi template ka hai, asal maloomat nahin:

| Jagah | Abhi likha hai | Kya karna hai |
|---|---|---|
| Certificate of Approval | "External Examiner name", "University address" | Examiner ka naam aur university likhein (ya department se poochein ke khaali chhorna hai) |
| Certificate of Approval | "Head of Department name" | HoD ka naam |
| Author's Declaration aur Certificate | "Date: date of thesis submission", "signature" | Asal date likhein; signature print karne ke baad karein |

### A2. Acknowledgements mein draft wali line maujood hai
- Pehle paragraph ke shuru mein likha hai: **"Draft for Ayesha to rewrite in her own words."** Ye line foran hatayein.
- Teesre paragraph mein **"names of colleagues or friends who helped"** placeholder hai. Yahan asal naam likhein ya ye hissa hata dein.
- Co-supervisor ka naam ek jagah **"Mr. Ehzaz Mustafa"** hai, jab ke Supervisory Committee ki table mein **"Dr. Ehzaz Mustafa"** hai. Dono jagah ek jaisa title likhein (jo sahi ho).
- Acknowledgements aap ke apne alfaaz mein hone chahiye. Ye wahi section hai jo examiner ko sab se zyada "personal" lagna chahiye.

### A3. Abstract mein ek lafz missing hai
Abhi likha hai:
> Since a weight learned through the policy gradient was found to be biased against safety, the final PAH learns the collision risk observed safety returns.

Sahi:
> Since a weight learned through the policy gradient was found to be biased against safety, the final PAH learns the collision risk **from** observed safety returns.

### A4. Chapter 1 mein ek jumla toota hua hai (1.1 Background, CTDE wala paragraph)
Abhi likha hai:
> During training, a centralized critic may use global information such as the state of the whole team during execution, each agent acts only on its own local observation [22].

Is jumle mein "during execution" se pehle jumla khatam hona chahiye tha, warna matlab ulta ho jata hai. Sahi:
> During training, a centralized critic may use global information such as the state of the whole team; during execution, each agent acts only on its own local observation [22].

### A5. Chapter 1 ka DA-MAPPO / IGAT-MARL wala paragraph (1.1)
Is paragraph mein ab bhi teen punctuation ghaltiyan hain:

Abhi:
> Studies on real-time target assignment do not model inter-UAV collisions explicitly for example, DA-MAPPO places ... at every decision step but represents the other UAVs in the swarm only by their relative positions [24]. Studies on collision avoidance model conflicts between UAVs in detail but have no goal structure for example, IGAT-MARL builds ...

Sahi:
> Studies on real-time target assignment do not model inter-UAV collisions explicitly**;** for example, DA-MAPPO places the result of a Hungarian assignment in each UAV's observation and updates it at every decision step**,** but represents the other UAVs in the swarm only by their relative positions [24]. Studies on collision avoidance model conflicts between UAVs in detail but have no goal structure**;** for example, IGAT-MARL builds a sparse conflict graph and applies graph attention over conflicting neighbours, but its agents are not required to reach any target [25].

(Is mein "neighbors" bhi "neighbours" ho gaya hai. Point B1 dekhein.)

### A6. Chapter 1 mein comma splices (do jumle sirf comma se jure hue)
Ye grammar ki ghalti hai jo examiners pakarte hain:

| Paragraph | Abhi | Sahi |
|---|---|---|
| Chapter 1, pehla paragraph | "...how one vehicle reaches one location, it becomes a problem of multi-UAV coordination." | "...how one vehicle reaches one location**;** it becomes a problem of multi-UAV coordination." |
| 1.1, search and rescue paragraph | "This interaction is the basic conflict of multi-UAV coordination, the decision to avoid a collision directly affects..." | "This interaction is the basic conflict of multi-UAV coordination**:** the decision to avoid a collision directly affects..." |
| 1.1, DRL paragraph | "Deep reinforcement learning (DRL) trains an agent in a simulated environment, the agent acts, receives reward signals and gradually improves..." | "Deep reinforcement learning (DRL) trains an agent in a simulated environment**:** the agent acts, receives reward signals and gradually improves..." |

### A7. Reference numbering ka order toot gaya hai (IEEE style)
IEEE style mein references ka number us tarteeb se hota hai jis mein wo **pehli dafa** text mein aate hain. Chapter 2 mein Curriculum Learning ka paragraph 2.7 se 2.2 mein shift hua, is liye **[80] aur [81]** ab **[66]** se pehle aa rahe hain. Examiner ko lagega ke references ghalat number hain.

**Hal:** Word mein numbers khud se badalne ki bajaye mujhe bata dein. Main references ko pehli dafa aane ki tarteeb se dobara number kar dungi (text ke andar bhi aur References list mein bhi). Is se koi content nahin badlega.

### A8. Equation ke hawale mein double brackets
Kuch jagah equation number do brackets mein likha hai:
- 3.11 Performance Metrics: "within the time limit **((3.2))**"
- Algorithm 3.3: "with GAE **((3.13))**", "**((3.14))**", "**((3.18))**"

Sahi: "(Equation 3.2)" ya sirf "(3.2)". Algorithm mein bhi "(3.13)", "(3.14)", "(3.18)".

### A9. Page count Word mein confirm karein
Chapter 3 aur 4 chhote karne ke baad thesis ka **100 pages se upar** hona Word mein check karna zaroori hai. Pehle **Ctrl+A aur F9** dabayein, taa ke Table of Contents, List of Figures, List of Tables aur List of Algorithms bharein. Phir total pages dekhein. Agar 100 se kam hon to mujhe batayein. Content barhane ke kayi munasib tareeqe hain, jaise Chapter 2 mein thora aur literature ya Appendix mein extra results.

---

## 3. B: Behtar hoga (should fix)

### B1. British aur American spelling ka mix
Poori thesis British spelling mein hai ("neighbour" 28 dafa, "behaviour", "manoeuvre", "modelled", "centre"). Lekin **teen jagah American spelling** hai:
- Abstract: "conflict **neighbors**", "conflict **neighborhood** count"
- Chapter 1 (1.1): "conflicting **neighbors**"

Teeno ko "neighbours" aur "neighbourhood" kar dein, taa ke poori thesis ek jaisi rahe.

### B2. "teammates" abhi bhi 5 jagah hai
Aap ne pehle poocha tha ke "teammate" kyun likha hai. Thesis mein UAV wali terminology chal rahi hai, is liye in jagah bhi "other UAVs" behtar hai:

| Jagah | Abhi | Behtar |
|---|---|---|
| 2.7, DA-MAPPO paragraph | "the relative positions of its teammates" | "the relative positions of the other UAVs" |
| 2.7, DA-MAPPO paragraph (aakhri jumla) | "teammates enter the observation only as relative positions" | "the other UAVs enter the observation only as relative positions" |
| Table 3.4 (do rows) | "relative positions of all teammates" | "relative positions of all other UAVs" |
| 4.5.1 | "Replacing the relative positions of all teammates" | "Replacing the relative positions of all other UAVs" |
| 4.8.5 | "observe all teammates" | "observe all other UAVs" |

### B3. "+30.0 pp" ko sirf safety value head ka contribution likha gaya hai
Section 4.5.1 mein saaf likha hai ke +30.0 pp ka step **do cheezon** ka hai: separate safety value head **aur** fixed weight ke saath arbitrated advantage. Lekin Table 4.8 (H3), Section 5.2.1 (objective 3) aur 5.4 mein isay sirf "separate safety value head" ka contribution likha hai. Examiner pooch sakta hai.

Behtar ye hai ke in jagah likhein: "the separate safety value head **together with the arbitrated advantage** (+30.0 pp)", ya ek jumla add karein ke ye step dono changes ka hai.

### B4. Table 3.1 (SciPy row) mein colon ki jagah semicolon
Abhi: "Hungarian algorithm (linear_sum_assignment) for target assignment**:** t distribution for confidence intervals"
Sahi: "Hungarian algorithm (linear_sum_assignment) for target assignment**;** t distribution for confidence intervals"

### B5. Section 3.9: "first five ... last five" lekin "nine methods"
Table 3.4 mein 10 methods hain (RMAPPO samait), aur text kehta hai "The first five ... The last five are the methods of the base papers". Baaqi thesis "nine methods" kehti hai, kyun ke RMAPPO main comparison mein nahin. Ek chhota jumla add karein:
> "RMAPPO did not learn under the shared hyperparameters and is therefore reported only in Appendix A, so the main comparison contains nine methods."

### B6. Table 4.7 ke note ka chhota harf
Table 4.7 ke neeche ka note chhote harf se shuru hota hai: "the values are descriptive; ...". Isay "**The** values are descriptive; ..." karein.

### B7. List of Abbreviations mein do abbreviations istemal nahin huin
**MLP** aur **PER** list mein hain, lekin text mein kahin istemal nahin huin ("prioritized experience replay" poora likha hai). Examiners ye cheez check karte hain. Dono ko list se hata dein, ya text mein pehli dafa abbreviation ke saath likhein.

### B8. Reference [30] ka saal
[30] Xu et al. ka arXiv number **2505.08448** hai, jo May 2025 ka paper hai, lekin reference mein saal **2026** likha hai. Agar ye paper 2026 mein kisi journal mein chhapa hai to journal ki details likhein, warna saal 2025 karein.

### B9. 2026 ke references ki details confirm karein
[24] Sheng et al., [25] Rezaee et al., [47] Shen et al., [66] Poudel and Moh aur [67] Khan et al. sab 2026 ke hain. Submission se pehle har ek ka volume, pages ya article number aur DOI publisher ki website se ek dafa match kar lein, kyun ke naye papers ki details aksar baad mein update hoti hain.

---

## 4. C: Optional (aap ki marzi)

### C1. Headings ka structure ek jaisa nahin
Aap ne Chapter 1, 2 aur 3 mein subsections hata diye hain, lekin Chapter 4 mein 4.x.y subsections hain (aap ne isay jaan boojh kar rakha), aur Chapter 5 mein 5.2.1 aur 5.2.2 hain. Ye ghalat nahin hai, kyun ke results chapter mein subsections aam hain. Lekin agar aap chahein to Chapter 5 ke do subsections bhi hata sakti hain, taa ke 1, 2, 3 aur 5 ek jaise hon aur sirf Chapter 4 detailed rahe.

### C2. Table 2.1 ki tarteeb
Summary of Related Work table mein studies na saal ke hisaab se hain na topic ke hisaab se (jaise 2015, 2016, 2017, 2018, 2022, 2018, 2024...). Behtar hai ke isay topic ke hisaab se group karein: pehle surveys, phir RL/MARL methods, phir UAV path planning, phir assignment, phir collision avoidance, aur aakhir mein do base papers.

### C3. Chapter 4 mein jo cheezen aur kam ho sakti hain
Agar page count 105 se zyada ho, to pichli baat-cheet wali **B list** (Table 4.5 seed 42, solvability check, Figure 4.1, learning signal paragraph, Figures 4.9, 4.10, 4.12) mein se kuch hataya ja sakta hai. Agar 100 ke qareeb ho to inhein rehne dein.

### C4. "Power calculation" ka zikr
Section 3.10 mein likha hai ke seeds ki tadaad "power calculation" se fix ki gayi, lekin ab us ke numbers nahin hain (Chapter 3 chhota karte waqt nikal gaye). Examiner pooch sakta hai. Ya to ek chhota jumla wapas rakhein ("ten seeds give a confidence half-width of about 1.6 pp"), ya viva mein ye number yaad rakhein.

---

## 5. Viva ke liye tayyari (examiner ye sawal pooch sakte hain)

| Mumkin sawal | Thesis mein jawab |
|---|---|
| PAH ko synopsis se kyun badla? | Section 4.2 aur Equation 4.1: policy gradient se seekha hua weight danger mein mission ki taraf jaata hai |
| +8.6 pp ka interval itna wide kyun hai? | 10 seeds, aur seed-to-seed variation. Section 4.4.1 aur 4.11.1 mein imaandaari se likha hai |
| Base-paper methods itne kam kyun aaye? | Shared hyperparameters, 2D environment aur kam training budget (4.7, 4.11.2). Comparison mechanisms ka hai, best performance ka nahin |
| RMAPPO zero kyun? | Appendix A: exploration noise collapse, implementation check pass |
| Target reassignments kyun nahin naape? | Limitation hai (Table 3.6 aur 5.5). Future work mein likha hai |
| Static targets mein performance kyun giri? | Tested wajah nahin hai, observation ke taur par report kiya hai (4.8.3) |
| PAH flight mein kya karta hai? | Kuch nahin. Sirf training mein hota hai, execution mein sirf actor chalta hai |
| Stage 2 par PAH aur τ-rule mein farq significant kyun nahin? | Kam UAVs, kam conflicts. Arbitration ka faida mushkil setting mein zyada hai |

---

## 6. Jo cheezen check kar ke sahi payi gayin

- **Long dashes:** poori thesis mein koi "—", "–" ya "--" nahin hai.
- **Nicknames:** B4, M, H jaise naam kahin nahin. Har jagah poore method names hain.
- **Synopsis ki terminology:** UAV, time-to-collision, arbitration weight, conflict neighbourhood count, decision step, evaluation episodes aur mission success rate sab consistent hain. "drone", "hazard" ya "discs" kahin nahin.
- **Figures aur tables:** Chapter 4 mein Figures 4.1 se 4.13 aur Tables 4.1 se 4.8 tarteeb mein hain. Har ek ka text mein hawala hai, aur har hawale wala figure ya table maujood hai.
- **Section ke hawale:** doosre chapters se Chapter 2, 3 aur 4 ke jitne "Section x.y" hawale hain, sab maujood sections ki taraf jaate hain.
- **Results ke numbers:** Abstract, Chapter 1, Chapter 4 aur Chapter 5 mein 86.8%, 82.7%, +8.6 pp [+1.7, +15.4], +15.4, +30.0, +14.3, 31/31 aur 10.0 pp har jagah ek jaise hain.
- **Tables ka hisaab:** Table 3.3 ka observation 2+2+2+24+20 = 50 elements, jo text ke mutabiq hai. Table 4.2 mein success, collision aur timeout ka jor 100% (rounding ke saath) hai.
- **References:** 83 references hain aur sab text mein kam az kam ek dafa cite hue hain. Koi reference bina citation ke nahin.

---

## 7. Agla qadam

1. **A1, A2 aur A9** aap khud Word mein karein (naam, date, acknowledgements, page count).
2. **A3 se A8 aur B1 se B7** text ki chhoti ghaltiyan hain. Aap kahein to main ye sab v6 mein ek saath theek kar doon (pehle Word band karna hoga), ya inhein ek nayi **v7** mein kar doon taa ke v6 waisi hi rahe.
3. **A7** (reference renumbering) main hi karun to behtar hai, kyun ke Word mein haath se karne mein ghalti ka khatra hai.
4. **B8 aur B9** ke liye publisher ki website par references check karne hain.
