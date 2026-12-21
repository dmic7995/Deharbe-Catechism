# Organizational Chart & Page-Layout Map — Deharbe’s *Complete Catechism*

- **Total Sections:** 86 | **QA Status:** `clean=8`, `minor=35`, `restructure=43` (`total_flags=885`)
- **Queue Status:** Ready for post-Einstein (`Tempus-et-Relativitas`) local-model recertification pass.

## Page Layout Regions Accounted For

| Book Division | Page Regions Accounted For |
| :--- | :--- |
| **Front Matter** (`FM-01`–`FM-03`) | Running Header, Front-Matter Prose / Abbreviations Key, Roman Page Number |
| **History of Revealed Religion** (`H-00`–`H-07`) | Running Header, Numbered Narrative Paragraphs, Scripture Citations, Bottom-of-Page *Questions for Examination*, Page Number |
| **Succession of Popes** (`H-08`) | Running Header, Multi-Column Chronological Table (Pontiff, Accession, Notes), Page Number |
| **Christian Doctrine (Parts I–III & Recap)** | Running Header, Numbered Question (`Q.`), Answer (`A.`), Indented Explanation & Proofs, `Application.` Callout, Page Number |

## Folder-Structure Organizational Chart

```text
Deharbe-Catechism/
├── corpus/00-front-matter/  [Front Matter — 3 sections]
│   ├── 01-preface.md  (FM-01 · pp. iii–iv · 0 Qs) [RESTRUCTURE: 13 flags]
│       └── Preface to the Sixth American Edition
│   ├── 02-teaching-of-the-catechism.md  (FM-02 · pp. iv–viii · 0 Qs) [MINOR: 1 flags]
│       └── The Teaching of the Catechism
│   └── 03-abbreviations-and-marks.md  (FM-03 · pp. 1–2 · 0 Qs) [RESTRUCTURE: 13 flags]
│       └── Explanation of Abbreviations and Marks
├── corpus/01-history-of-revealed-religion/  [History of Revealed Religion — 9 sections]
│   ├── 00-introduction.md  (H-00 · pp. 3–6 · 0 Qs) [RESTRUCTURE: 7 flags]
│       └── Introduction: Religion & Divine Revelation
│   ├── 01-before-christ-adam-to-moses.md  (H-01 · pp. 7–11 · 1 Qs) [MINOR: 3 flags]
│       └── I.1 Before Christ: From Adam to Moses
│   ├── 02-before-christ-moses-to-christ.md  (H-02 · pp. 11–18 · 1 Qs) [RESTRUCTURE: 5 flags]
│       └── I.2 Before Christ: From Moses to Christ
│   ├── 03-history-of-christ.md  (H-03 · pp. 18–25 · 0 Qs) [RESTRUCTURE: 6 flags]
│       └── II. History of Christ
│   ├── 04-church-ascension-to-constantine.md  (H-04 · pp. 25–30 · 0 Qs) [RESTRUCTURE: 4 flags]
│       └── III.1 The Church: Ascension to Constantine
│   ├── 05-church-constantine-to-protestantism.md  (H-05 · pp. 30–42 · 0 Qs) [RESTRUCTURE: 12 flags]
│       └── III.2 The Church: Constantine to Protestantism
│   ├── 06-church-protestantism-to-present.md  (H-06 · pp. 42–57 · 1 Qs) [RESTRUCTURE: 17 flags]
│       └── III.3 The Church: Protestantism to the Present
│   ├── 07-concluding-remarks.md  (H-07 · pp. 57–62 · 1 Qs) [RESTRUCTURE: 26 flags]
│       └── Concluding Remarks on Revealed Religion
│   └── 08-chronological-succession-of-popes.md  (H-08 · pp. 63–69 · 0 Qs) [RESTRUCTURE: 471 flags]
│       └── Chronological Succession of the Popes
├── corpus/02-part-i-on-faith/  [Part I — On Faith — 29 sections]
│   ├── 00-introduction-christian-doctrine.md  (P1-00 · pp. 70–72 · 13 Qs) [RESTRUCTURE: 7 flags]
│       └── Introduction to Christian Doctrine
│   ├── 01-faith-nature-and-necessity.md  (P1-C1-S1 · pp. 73–75 · 8 Qs) [MINOR: 1 flags]
│       └── Ch. I §1: Nature and Necessity of Faith
│   ├── 02-faith-object-and-rule.md  (P1-C1-S2 · pp. 75–77 · 9 Qs) [RESTRUCTURE: 4 flags]
│       └── Ch. I §2: Object and Rule of Faith
│   ├── 03-faith-mysteries.md  (P1-C1-S3 · pp. 77 · 3 Qs) [CLEAN: 0 flags]
│       └── Ch. I §3: Mysteries
│   ├── 04-faith-holy-scripture.md  (P1-C1-S4 · pp. 77–80 · 11 Qs) [CLEAN: 0 flags]
│       └── Ch. I §4: Holy Scripture
│   ├── 05-faith-tradition.md  (P1-C1-S5 · pp. 80–82 · 7 Qs) [CLEAN: 0 flags]
│       └── Ch. I §5: Tradition
│   ├── 06-faith-qualities.md  (P1-C1-S6 · pp. 82–84 · 15 Qs) [MINOR: 3 flags]
│       └── Ch. I §6: Qualities of Faith
│   ├── 07-creed-art1-god-attributes.md  (P1-C2-A1-S1 · pp. 85–91 · 32 Qs) [RESTRUCTURE: 8 flags]
│       └── Creed Art. I §1: God and His Attributes
│   ├── 08-creed-art1-three-divine-persons.md  (P1-C2-A1-S2 · pp. 92–94 · 12 Qs) [CLEAN: 0 flags]
│       └── Creed Art. I §2: The Three Divine Persons
│   ├── 09-creed-art1-creation-government.md  (P1-C2-A1-S3 · pp. 94–97 · 13 Qs) [RESTRUCTURE: 4 flags]
│       └── Creed Art. I §3: Creation and Government of the World
│   ├── 10-creed-art1-angels.md  (P1-C2-A1-S4 · pp. 98–100 · 10 Qs) [MINOR: 3 flags]
│       └── Creed Art. I §4: The Angels
│   ├── 11-creed-art1-man-and-fall.md  (P1-C2-A1-S5 · pp. 100–105 · 22 Qs) [MINOR: 3 flags]
│       └── Creed Art. I §5: Man and His Fall
│   ├── 12-creed-art2-jesus-christ-intro.md  (P1-C2-A2-S0 · pp. 105–107 · 8 Qs) [RESTRUCTURE: 5 flags]
│       └── Creed Art. II: Jesus Christ, His Only Son
│   ├── 13-creed-art2-promised-messias.md  (P1-C2-A2-S1 · pp. 107–111 · 11 Qs) [MINOR: 3 flags]
│       └── Creed Art. II §1: Jesus Christ the Promised Messias
│   ├── 14-creed-art2-true-god.md  (P1-C2-A2-S2 · pp. 111–115 · 11 Qs) [RESTRUCTURE: 4 flags]
│       └── Creed Art. II §2: Jesus Christ, True God
│   ├── 15-creed-art3-incarnation.md  (P1-C2-A3 · pp. 115–118 · 15 Qs) [RESTRUCTURE: 5 flags]
│       └── Creed Art. III: Conceived by the Holy Ghost, Born of the Virgin Mary
│   ├── 16-creed-art4-passion-death.md  (P1-C2-A4 · pp. 118–121 · 15 Qs) [MINOR: 2 flags]
│       └── Creed Art. IV: Suffered under Pontius Pilate
│   ├── 17-creed-art5-descent-resurrection.md  (P1-C2-A5 · pp. 121–124 · 7 Qs) [MINOR: 3 flags]
│       └── Creed Art. V: Descended into Hell; Rose Again
│   ├── 18-creed-art6-ascension.md  (P1-C2-A6 · pp. 124–125 · 5 Qs) [MINOR: 2 flags]
│       └── Creed Art. VI: Ascended into Heaven
│   ├── 19-creed-art7-judgment.md  (P1-C2-A7 · pp. 125–128 · 11 Qs) [RESTRUCTURE: 6 flags]
│       └── Creed Art. VII: From Thence He Shall Come to Judge
│   ├── 20-creed-art8-holy-ghost.md  (P1-C2-A8 · pp. 128–131 · 13 Qs) [MINOR: 3 flags]
│       └── Creed Art. VIII: I Believe in the Holy Ghost
│   ├── 21-creed-art9-church-government.md  (P1-C2-A9-S1 · pp. 131–138 · 24 Qs) [RESTRUCTURE: 4 flags]
│       └── Creed Art. IX §1: The Church & Her Government
│   ├── 22-creed-art9-marks-of-church.md  (P1-C2-A9-S2 · pp. 138–142 · 12 Qs) [RESTRUCTURE: 8 flags]
│       └── Creed Art. IX §2: The Marks of the Church
│   ├── 23-creed-art9-end-and-qualities.md  (P1-C2-A9-S3 · pp. 142–148 · 20 Qs) [MINOR: 3 flags]
│       └── Creed Art. IX §3: End and Qualities of the Church
│   ├── 24-creed-art9-salvation-in-church.md  (P1-C2-A9-S4 · pp. 148–150 · 10 Qs) [MINOR: 2 flags]
│       └── Creed Art. IX §4: Salvation in the True Church Alone
│   ├── 25-creed-art9-communion-of-saints.md  (P1-C2-A9-S5 · pp. 150–152 · 10 Qs) [MINOR: 1 flags]
│       └── Creed Art. IX §5: The Communion of Saints
│   ├── 26-creed-art10-forgiveness-of-sins.md  (P1-C2-A10 · pp. 152–153 · 4 Qs) [MINOR: 2 flags]
│       └── Creed Art. X: The Forgiveness of Sins
│   ├── 27-creed-art11-resurrection-of-body.md  (P1-C2-A11 · pp. 153–156 · 11 Qs) [MINOR: 3 flags]
│       └── Creed Art. XI: The Resurrection of the Body
│   └── 28-creed-art12-life-everlasting.md  (P1-C2-A12 · pp. 156–160 · 14 Qs) [MINOR: 1 flags]
│       └── Creed Art. XII: Life Everlasting
├── corpus/03-part-ii-the-commandments/  [Part II — The Commandments — 24 sections]
│   ├── 01-commandments-in-general.md  (P2-C1-S0 · pp. 161–162 · 4 Qs) [MINOR: 1 flags]
│       └── Ch. I: The Commandments in General & Charity
│   ├── 02-love-of-god.md  (P2-C1-S1 · pp. 162–164 · 10 Qs) [CLEAN: 0 flags]
│       └── Ch. I §1: The Love of God
│   ├── 03-love-of-neighbor.md  (P2-C1-S2 · pp. 164–169 · 22 Qs) [MINOR: 3 flags]
│       └── Ch. I §2: The Love of Our Neighbor
│   ├── 04-christian-self-love.md  (P2-C1-S3 · pp. 169–171 · 10 Qs) [MINOR: 3 flags]
│       └── Ch. I §3: Christian Self-Love
│   ├── 05-ten-commandments-intro.md  (P2-C2-00 · pp. 171–172 · 5 Qs) [MINOR: 2 flags]
│       └── Ch. II: The Ten Commandments in General
│   ├── 06-cmd-01-worship-of-god.md  (P2-C2-01A · pp. 172–177 · 26 Qs) [MINOR: 2 flags]
│       └── 1st Commandment §1: Honor and Worship of God
│   ├── 07-cmd-01-veneration-of-saints.md  (P2-C2-01B · pp. 177–182 · 19 Qs) [RESTRUCTURE: 4 flags]
│       └── 1st Commandment §2: Veneration & Invocation of Saints
│   ├── 08-cmd-02-name-of-god.md  (P2-C2-02 · pp. 182–186 · 16 Qs) [RESTRUCTURE: 4 flags]
│       └── 2nd Commandment: Holy Name of God
│   ├── 09-cmd-03-lords-day.md  (P2-C2-03 · pp. 186–189 · 8 Qs) [MINOR: 1 flags]
│       └── 3rd Commandment: Keep Holy the Sabbath Day
│   ├── 10-cmd-04-parents-superiors.md  (P2-C2-04 · pp. 189–197 · 23 Qs) [RESTRUCTURE: 4 flags]
│       └── 4th Commandment: Honor Father and Mother
│   ├── 11-cmd-05-thou-shalt-not-kill.md  (P2-C2-05 · pp. 197–200 · 16 Qs) [CLEAN: 0 flags]
│       └── 5th Commandment: Thou Shalt Not Kill
│   ├── 12-cmd-06-09-purity.md  (P2-C2-06 · pp. 200–204 · 13 Qs) [CLEAN: 0 flags]
│       └── 6th & 9th Commandments: Chastity and Purity
│   ├── 13-cmd-07-justice-property.md  (P2-C2-07 · pp. 204–207 · 14 Qs) [MINOR: 2 flags]
│       └── 7th Commandment: Justice & Property
│   ├── 14-cmd-08-truthfulness.md  (P2-C2-08 · pp. 207–211 · 16 Qs) [MINOR: 2 flags]
│       └── 8th Commandment: Truthfulness & Reputation
│   ├── 15-cmd-10-covetousness.md  (P2-C2-10 · pp. 211–212 · 4 Qs) [MINOR: 2 flags]
│       └── 10th Commandment: Coveting Neighbor's Goods
│   ├── 16-church-commandments-intro.md  (P2-C3-00 · pp. 212–213 · 6 Qs) [MINOR: 1 flags]
│       └── Ch. III: The Six Commandments of the Church
│   ├── 17-church-cmd-01-mass-holydays.md  (P2-C3-01 · pp. 213–217 · 10 Qs) [MINOR: 3 flags]
│       └── Church 1st Commandment: Sundays & Holydays
│   ├── 18-church-cmd-02-fast-abstinence.md  (P2-C3-02 · pp. 217–221 · 14 Qs) [MINOR: 2 flags]
│       └── Church 2nd Commandment: Fasting & Abstinence
│   ├── 19-church-cmd-03-to-06.md  (P2-C3-03 · pp. 221–223 · 9 Qs) [MINOR: 2 flags]
│       └── Church 3rd–6th Commandments: Confession, Easter Duty, Support & Marriage
│   ├── 20-sin-in-general.md  (P2-C4-S1 · pp. 223–226 · 12 Qs) [MINOR: 3 flags]
│       └── Ch. IV §1: Sin in General
│   ├── 21-sin-kinds-mortal-venial.md  (P2-C4-S2 · pp. 226–229 · 13 Qs) [MINOR: 2 flags]
│       └── Ch. IV §2: Different Kinds of Sin (Mortal & Venial)
│   ├── 22-sin-capital-and-crying.md  (P2-C4-S3 · pp. 229–231 · 7 Qs) [CLEAN: 0 flags]
│       └── Ch. IV §3: Capital Sins & Sins Against the Holy Ghost
│   ├── 23-virtue.md  (P2-C5-S1 · pp. 231–236 · 20 Qs) [RESTRUCTURE: 8 flags]
│       └── Ch. V §1: Virtue (Theological & Cardinal)
│   └── 24-christian-perfection.md  (P2-C5-S2 · pp. 236–241 · 21 Qs) [RESTRUCTURE: 10 flags]
│       └── Ch. V §2: Christian Perfection
├── corpus/04-part-iii-the-means-of-grace/  [Part III — The Means of Grace — 20 sections]
│   ├── 01-grace-of-assistance.md  (P3-C1-S1 · pp. 242–244 · 9 Qs) [MINOR: 2 flags]
│       └── Ch. I §1: Grace in General & Actual Grace
│   ├── 02-grace-of-sanctification.md  (P3-C1-S2 · pp. 244–249 · 22 Qs) [RESTRUCTURE: 6 flags]
│       └── Ch. I §2: Sanctifying Grace & Justification
│   ├── 03-sacraments-in-general.md  (P3-C2-00 · pp. 249–252 · 14 Qs) [MINOR: 2 flags]
│       └── Ch. II: The Sacraments in General
│   ├── 04-baptism.md  (P3-C2-01 · pp. 252–257 · 24 Qs) [RESTRUCTURE: 4 flags]
│       └── Sacrament I: Baptism
│   ├── 05-confirmation.md  (P3-C2-02 · pp. 257–261 · 20 Qs) [RESTRUCTURE: 4 flags]
│       └── Sacrament II: Confirmation
│   ├── 06-eucharist-real-presence.md  (P3-C2-03A · pp. 261–265 · 17 Qs) [RESTRUCTURE: 7 flags]
│       └── Sacrament III §1: Real Presence in the Eucharist
│   ├── 07-eucharist-holy-mass.md  (P3-C2-03B · pp. 265–272 · 21 Qs) [RESTRUCTURE: 8 flags]
│       └── Sacrament III §2: The Holy Sacrifice of the Mass
│   ├── 08-eucharist-holy-communion.md  (P3-C2-03C · pp. 272–279 · 29 Qs) [RESTRUCTURE: 15 flags]
│       └── Sacrament III §3: Holy Communion
│   ├── 09-penance-intro-examination.md  (P3-C2-04A · pp. 279–283 · 22 Qs) [RESTRUCTURE: 7 flags]
│       └── Sacrament IV §1: Penance & Examination of Conscience
│   ├── 10-penance-contrition-resolution.md  (P3-C2-04B · pp. 283–288 · 25 Qs) [RESTRUCTURE: 5 flags]
│       └── Sacrament IV §2–3: Contrition & Resolution of Amendment
│   ├── 11-penance-confession-satisfaction.md  (P3-C2-04C · pp. 288–295 · 33 Qs) [RESTRUCTURE: 8 flags]
│       └── Sacrament IV §4–5: Confession & Satisfaction
│   ├── 12-penance-indulgences.md  (P3-C2-04D · pp. 295–298 · 16 Qs) [RESTRUCTURE: 8 flags]
│       └── Sacrament IV §6: Indulgences
│   ├── 13-extreme-unction.md  (P3-C2-05 · pp. 298–301 · 15 Qs) [RESTRUCTURE: 16 flags]
│       └── Sacrament V: Extreme Unction
│   ├── 14-holy-orders.md  (P3-C2-06 · pp. 301–304 · 12 Qs) [MINOR: 3 flags]
│       └── Sacrament VI: Holy Orders
│   ├── 15-matrimony.md  (P3-C2-07 · pp. 304–311 · 18 Qs) [RESTRUCTURE: 11 flags]
│       └── Sacrament VII: Matrimony
│   ├── 16-prayer-in-general.md  (P3-C3-S1 · pp. 311–315 · 25 Qs) [RESTRUCTURE: 10 flags]
│       └── Ch. III §1–2: Prayer in General & Meditation
│   ├── 17-lords-prayer.md  (P3-C3-S3 · pp. 315–319 · 22 Qs) [RESTRUCTURE: 12 flags]
│       └── Ch. III §3: The Lord's Prayer
│   ├── 18-angelical-salutation.md  (P3-C3-S4 · pp. 319–323 · 17 Qs) [RESTRUCTURE: 6 flags]
│       └── Ch. III §4: The Angelical Salutation (Hail Mary)
│   ├── 19-sacramentals.md  (P3-C4 · pp. 323–326 · 12 Qs) [RESTRUCTURE: 10 flags]
│       └── Ch. IV: Sacramentals
│   └── 20-religious-practices-ceremonies.md  (P3-C5 · pp. 326–329 · 15 Qs) [RESTRUCTURE: 8 flags]
│       └── Ch. V: Religious Practices and Ceremonies
├── corpus/05-recapitulation/  [Recapitulation — 1 sections]
│   └── 01-recapitulation.md  (REC-01 · pp. 330 · 0 Qs) [RESTRUCTURE: 4 flags]
│       └── Recapitulation of Christian Doctrine
```