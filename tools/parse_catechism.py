#!/usr/bin/env python3
"""
parse_catechism.py — Digitizes and collates Deharbe's Complete Catechism of the Catholic Religion
(6th American Edition, 1924) from the archive.org OCR text into:
  1. corpus/  (hierarchical Markdown files by Part, Chapter, Article, and Section)
  2. data/    (sharded <400 KB JSON chunks, sections.json, lessons.json, status.json, catechism_meta.json)
"""

import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_TXT = Path(
    "/Users/danielmichael/.gemini/antigravity-cli/brain/66aa6ddd-f996-4caa-bd99-963d8080d2d1/scratch/deharbe_archive.txt"
)

OCR_REPLACEMENTS = [
    (r"\bEevelation\b", "Revelation"),
    (r"\bEevealed\b", "Revealed"),
    (r"\bEeligion\b", "Religion"),
    (r"\bEeligions\b", "Religions"),
    (r"\bEedeemer\b", "Redeemer"),
    (r"\bEedemption\b", "Redemption"),
    (r"\bEule\b", "Rule"),
    (r"\bEesolution\b", "Resolution"),
    (r"\bEecapitulation\b", "Recapitulation"),
    (r"\bEesurrection\b", "Resurrection"),
    (r"\bEemarks\b", "Remarks"),
    (r"\bKEMAEKS\b", "REMARKS"),
    (r"\bEel\.\b", "Rel."),
    (r"\bBeal Presence\b", "Real Presence"),
    (r"\bConstantino\b", "Constantine"),
    (r"\bEise of\b", "Rise of"),
    (r"\bPEEFACE\b", "PREFACE"),
    (r"\bSHOET HISTOEY\b", "SHORT HISTORY"),
    (r"\bCHEISTIAN DOCTEINE\b", "CHRISTIAN DOCTRINE"),
    (r"\bPAKT\b", "PART"),
    (r"\bPART  L\b", "PART I."),
    (r"\bPART L\b", "PART I."),
    (r"\bCHAPTER    11\.", "CHAPTER II."),
    (r"\bCHAPTER   y\.", "CHAPTER V."),
    (r"\bChiep\b", "Chief"),
    (r"\bTPIE\b", "THE"),
    (r"\bO71\b", "On"),
    (r"\bO/i\b", "On"),
    (r"\bOil Christian\b", "On Christian"),
    (r"\bMar'ks\b", "Marks"),
    (r"\bhinds of Sin\b", "kinds of Sin"),
    (r"\bl-inds of Sin\b", "kinds of Sin"),
    (r"\bAmendmeni\b", "Amendment"),
    (r"\bTlie\b", "The"),
    (r"\biviJl\b", "will"),
    (r"\bPiux X\.", "Pius X."),
    (r"\bBenedict XIY\.", "Benedict XIV."),
    (r"\bXIY\.", "XIV."),
    (r"\bmth\b", "with"),
    (r"\bFausevs\b", "Fauss."),
    (r"\bWc\. are\b", "we are"),
    (r"\b^", ""),
]


def clean_ocr_line(line: str) -> str:
    s = line.rstrip("\r\n")
    # Collapse multiple spaces
    s = re.sub(r"  +", " ", s).strip()
    for pat, rep in OCR_REPLACEMENTS:
        if pat.startswith(r"\b"):
            s = re.sub(pat, rep, s)
        else:
            s = s.replace(pat.lstrip("\\b"), rep)
    # Fix common OCR artefacts
    s = s.replace("Eevelation", "Revelation").replace("Eeligion", "Religion")
    s = s.replace("Eedeemer", "Redeemer").replace("Eecapitulation", "Recapitulation")
    s = s.replace("Eesurrection", "Resurrection").replace("Eesolution", "Resolution")
    s = s.replace("Eule", "Rule").replace("Eemarks", "Remarks")
    s = s.replace("Constantino", "Constantine")
    s = s.replace("  ", " ").strip()
    return s


def is_running_header(s: str) -> bool:
    if not s:
        return False
    # Roman or Arabic page numbers, including OCR noise like 'iii ! ^ ..', '73 "', 'vi'
    if re.match(r'^([ivxlcdm]+|\d+)\s*[!^."\'`*,\-]*\s*$', s, re.I):
        return True
    if re.match(r'^(\d+\s+)?CATECHISM OF THE CATHOLIC\s*(RELIGION|EELIGION)?(\s+\d+)?$', s, re.I):
        return True
    if re.match(
        r'^([ivxlcdm]+\s+|\d+\s+)?(PREFACE|TEACHING OF THE CATECHISM|CONTENTS|HISTORY OF REVEALED RELIGION|CHRISTIAN DOCTRINE|THE APOSTLES\' CREED|ON THE COMMANDMENTS|THE MEANS OF GRACE|THE SACRAMENTS|PRAYER|SACRAMENTALS)(\s+([ivxlcdm]+|\d+))?$',
        s,
        re.I,
    ):
        return True
    if re.match(r'^\d+\s+(HISTORY OF|ON FAITH|THE COMMANDMENTS|THE MEANS OF GRACE|THE SACRAMENTS|PRAYER|SACRAMENTALS)', s, re.I):
        return True
    return False


# Canonical section markers (line index 0-based or regex match after line 650)
SECTIONS_SPEC = [
    # Front Matter
    ("FM-01", "00-front-matter", "01-preface.md", "Front Matter", "Preface to the Sixth American Edition", "iii–iv", 75, 165, "part-00-history"),
    ("FM-02", "00-front-matter", "02-teaching-of-the-catechism.md", "Front Matter", "The Teaching of the Catechism", "iv–viii", 166, 316, "part-00-history"),
    ("FM-03", "00-front-matter", "03-abbreviations-and-marks.md", "Front Matter", "Explanation of Abbreviations and Marks", "1–2", 650, 667, "part-00-history"),
    # History of Revealed Religion
    ("H-00", "01-history-of-revealed-religion", "00-introduction.md", "History of Revealed Religion", "Introduction: Religion & Divine Revelation", "3–6", 668, 806, "part-00-history"),
    ("H-01", "01-history-of-revealed-religion", "01-before-christ-adam-to-moses.md", "History of Revealed Religion", "I.1 Before Christ: From Adam to Moses", "7–11", 807, 1021, "part-00-history"),
    ("H-02", "01-history-of-revealed-religion", "02-before-christ-moses-to-christ.md", "History of Revealed Religion", "I.2 Before Christ: From Moses to Christ", "11–18", 1022, 1338, "part-00-history"),
    ("H-03", "01-history-of-revealed-religion", "03-history-of-christ.md", "History of Revealed Religion", "II. History of Christ", "18–25", 1339, 1616, "part-00-history"),
    ("H-04", "01-history-of-revealed-religion", "04-church-ascension-to-constantine.md", "History of Revealed Religion", "III.1 The Church: Ascension to Constantine", "25–30", 1617, 1875, "part-00-history"),
    ("H-05", "01-history-of-revealed-religion", "05-church-constantine-to-protestantism.md", "History of Revealed Religion", "III.2 The Church: Constantine to Protestantism", "30–42", 1876, 2380, "part-00-history"),
    ("H-06", "01-history-of-revealed-religion", "06-church-protestantism-to-present.md", "History of Revealed Religion", "III.3 The Church: Protestantism to the Present", "42–57", 2381, 3032, "part-00-history"),
    ("H-07", "01-history-of-revealed-religion", "07-concluding-remarks.md", "History of Revealed Religion", "Concluding Remarks on Revealed Religion", "57–62", 3033, 3330, "part-00-history"),
    ("H-08", "01-history-of-revealed-religion", "08-chronological-succession-of-popes.md", "History of Revealed Religion", "Chronological Succession of the Popes", "63–69", 3331, 5675, "part-00-history"),
    # Part I: On Faith
    ("P1-00", "02-part-i-on-faith", "00-introduction-christian-doctrine.md", "Part I — On Faith", "Introduction to Christian Doctrine", "70–72", 5676, 5816, "part-01-faith"),
    ("P1-C1-S1", "02-part-i-on-faith", "01-faith-nature-and-necessity.md", "Part I — On Faith", "Ch. I §1: Nature and Necessity of Faith", "73–75", 5817, 5928, "part-01-faith"),
    ("P1-C1-S2", "02-part-i-on-faith", "02-faith-object-and-rule.md", "Part I — On Faith", "Ch. I §2: Object and Rule of Faith", "75–77", 5929, 6030, "part-01-faith"),
    ("P1-C1-S3", "02-part-i-on-faith", "03-faith-mysteries.md", "Part I — On Faith", "Ch. I §3: Mysteries", "77", 6031, 6060, "part-01-faith"),
    ("P1-C1-S4", "02-part-i-on-faith", "04-faith-holy-scripture.md", "Part I — On Faith", "Ch. I §4: Holy Scripture", "77–80", 6061, 6223, "part-01-faith"),
    ("P1-C1-S5", "02-part-i-on-faith", "05-faith-tradition.md", "Part I — On Faith", "Ch. I §5: Tradition", "80–82", 6224, 6311, "part-01-faith"),
    ("P1-C1-S6", "02-part-i-on-faith", "06-faith-qualities.md", "Part I — On Faith", "Ch. I §6: Qualities of Faith", "82–84", 6312, 6474, "part-01-faith"),
    ("P1-C2-A1-S1", "02-part-i-on-faith", "07-creed-art1-god-attributes.md", "Part I — On Faith", "Creed Art. I §1: God and His Attributes", "85–91", 6475, 6844, "part-01-faith"),
    ("P1-C2-A1-S2", "02-part-i-on-faith", "08-creed-art1-three-divine-persons.md", "Part I — On Faith", "Creed Art. I §2: The Three Divine Persons", "92–94", 6845, 6972, "part-01-faith"),
    ("P1-C2-A1-S3", "02-part-i-on-faith", "09-creed-art1-creation-government.md", "Part I — On Faith", "Creed Art. I §3: Creation and Government of the World", "94–97", 6973, 7148, "part-01-faith"),
    ("P1-C2-A1-S4", "02-part-i-on-faith", "10-creed-art1-angels.md", "Part I — On Faith", "Creed Art. I §4: The Angels", "98–100", 7149, 7269, "part-01-faith"),
    ("P1-C2-A1-S5", "02-part-i-on-faith", "11-creed-art1-man-and-fall.md", "Part I — On Faith", "Creed Art. I §5: Man and His Fall", "100–105", 7270, 7524, "part-01-faith"),
    ("P1-C2-A2-S0", "02-part-i-on-faith", "12-creed-art2-jesus-christ-intro.md", "Part I — On Faith", "Creed Art. II: Jesus Christ, His Only Son", "105–107", 7525, 7638, "part-01-faith"),
    ("P1-C2-A2-S1", "02-part-i-on-faith", "13-creed-art2-promised-messias.md", "Part I — On Faith", "Creed Art. II §1: Jesus Christ the Promised Messias", "107–111", 7639, 7824, "part-01-faith"),
    ("P1-C2-A2-S2", "02-part-i-on-faith", "14-creed-art2-true-god.md", "Part I — On Faith", "Creed Art. II §2: Jesus Christ, True God", "111–115", 7825, 8037, "part-01-faith"),
    ("P1-C2-A3", "02-part-i-on-faith", "15-creed-art3-incarnation.md", "Part I — On Faith", "Creed Art. III: Conceived by the Holy Ghost, Born of the Virgin Mary", "115–118", 8038, 8213, "part-01-faith"),
    ("P1-C2-A4", "02-part-i-on-faith", "16-creed-art4-passion-death.md", "Part I — On Faith", "Creed Art. IV: Suffered under Pontius Pilate", "118–121", 8214, 8379, "part-01-faith"),
    ("P1-C2-A5", "02-part-i-on-faith", "17-creed-art5-descent-resurrection.md", "Part I — On Faith", "Creed Art. V: Descended into Hell; Rose Again", "121–124", 8380, 8511, "part-01-faith"),
    ("P1-C2-A6", "02-part-i-on-faith", "18-creed-art6-ascension.md", "Part I — On Faith", "Creed Art. VI: Ascended into Heaven", "124–125", 8512, 8570, "part-01-faith"),
    ("P1-C2-A7", "02-part-i-on-faith", "19-creed-art7-judgment.md", "Part I — On Faith", "Creed Art. VII: From Thence He Shall Come to Judge", "125–128", 8571, 8733, "part-01-faith"),
    ("P1-C2-A8", "02-part-i-on-faith", "20-creed-art8-holy-ghost.md", "Part I — On Faith", "Creed Art. VIII: I Believe in the Holy Ghost", "128–131", 8734, 8907, "part-01-faith"),
    ("P1-C2-A9-S1", "02-part-i-on-faith", "21-creed-art9-church-government.md", "Part I — On Faith", "Creed Art. IX §1: The Church & Her Government", "131–138", 8908, 9280, "part-01-faith"),
    ("P1-C2-A9-S2", "02-part-i-on-faith", "22-creed-art9-marks-of-church.md", "Part I — On Faith", "Creed Art. IX §2: The Marks of the Church", "138–142", 9281, 9492, "part-01-faith"),
    ("P1-C2-A9-S3", "02-part-i-on-faith", "23-creed-art9-end-and-qualities.md", "Part I — On Faith", "Creed Art. IX §3: End and Qualities of the Church", "142–148", 9493, 9770, "part-01-faith"),
    ("P1-C2-A9-S4", "02-part-i-on-faith", "24-creed-art9-salvation-in-church.md", "Part I — On Faith", "Creed Art. IX §4: Salvation in the True Church Alone", "148–150", 9771, 9904, "part-01-faith"),
    ("P1-C2-A9-S5", "02-part-i-on-faith", "25-creed-art9-communion-of-saints.md", "Part I — On Faith", "Creed Art. IX §5: The Communion of Saints", "150–152", 9905, 10012, "part-01-faith"),
    ("P1-C2-A10", "02-part-i-on-faith", "26-creed-art10-forgiveness-of-sins.md", "Part I — On Faith", "Creed Art. X: The Forgiveness of Sins", "152–153", 10013, 10060, "part-01-faith"),
    ("P1-C2-A11", "02-part-i-on-faith", "27-creed-art11-resurrection-of-body.md", "Part I — On Faith", "Creed Art. XI: The Resurrection of the Body", "153–156", 10061, 10202, "part-01-faith"),
    ("P1-C2-A12", "02-part-i-on-faith", "28-creed-art12-life-everlasting.md", "Part I — On Faith", "Creed Art. XII: Life Everlasting", "156–160", 10203, 10417, "part-01-faith"),
    # Part II: The Commandments
    ("P2-C1-S0", "03-part-ii-the-commandments", "01-commandments-in-general.md", "Part II — The Commandments", "Ch. I: The Commandments in General & Charity", "161–162", 10418, 10481, "part-02-commandments"),
    ("P2-C1-S1", "03-part-ii-the-commandments", "02-love-of-god.md", "Part II — The Commandments", "Ch. I §1: The Love of God", "162–164", 10482, 10598, "part-02-commandments"),
    ("P2-C1-S2", "03-part-ii-the-commandments", "03-love-of-neighbor.md", "Part II — The Commandments", "Ch. I §2: The Love of Our Neighbor", "164–169", 10599, 10847, "part-02-commandments"),
    ("P2-C1-S3", "03-part-ii-the-commandments", "04-christian-self-love.md", "Part II — The Commandments", "Ch. I §3: Christian Self-Love", "169–171", 10848, 10960, "part-02-commandments"),
    ("P2-C2-00", "03-part-ii-the-commandments", "05-ten-commandments-intro.md", "Part II — The Commandments", "Ch. II: The Ten Commandments in General", "171–172", 10961, 11030, "part-02-commandments"),
    ("P2-C2-01A", "03-part-ii-the-commandments", "06-cmd-01-worship-of-god.md", "Part II — The Commandments", "1st Commandment §1: Honor and Worship of God", "172–177", 11031, 11308, "part-02-commandments"),
    ("P2-C2-01B", "03-part-ii-the-commandments", "07-cmd-01-veneration-of-saints.md", "Part II — The Commandments", "1st Commandment §2: Veneration & Invocation of Saints", "177–182", 11309, 11559, "part-02-commandments"),
    ("P2-C2-02", "03-part-ii-the-commandments", "08-cmd-02-name-of-god.md", "Part II — The Commandments", "2nd Commandment: Holy Name of God", "182–186", 11560, 11769, "part-02-commandments"),
    ("P2-C2-03", "03-part-ii-the-commandments", "09-cmd-03-lords-day.md", "Part II — The Commandments", "3rd Commandment: Keep Holy the Sabbath Day", "186–189", 11770, 11904, "part-02-commandments"),
    ("P2-C2-04", "03-part-ii-the-commandments", "10-cmd-04-parents-superiors.md", "Part II — The Commandments", "4th Commandment: Honor Father and Mother", "189–197", 11905, 12299, "part-02-commandments"),
    ("P2-C2-05", "03-part-ii-the-commandments", "11-cmd-05-thou-shalt-not-kill.md", "Part II — The Commandments", "5th Commandment: Thou Shalt Not Kill", "197–200", 12300, 12487, "part-02-commandments"),
    ("P2-C2-06", "03-part-ii-the-commandments", "12-cmd-06-09-purity.md", "Part II — The Commandments", "6th & 9th Commandments: Chastity and Purity", "200–204", 12488, 12668, "part-02-commandments"),
    ("P2-C2-07", "03-part-ii-the-commandments", "13-cmd-07-justice-property.md", "Part II — The Commandments", "7th Commandment: Justice & Property", "204–207", 12669, 12833, "part-02-commandments"),
    ("P2-C2-08", "03-part-ii-the-commandments", "14-cmd-08-truthfulness.md", "Part II — The Commandments", "8th Commandment: Truthfulness & Reputation", "207–211", 12834, 13043, "part-02-commandments"),
    ("P2-C2-10", "03-part-ii-the-commandments", "15-cmd-10-covetousness.md", "Part II — The Commandments", "10th Commandment: Coveting Neighbor's Goods", "211–212", 13044, 13091, "part-02-commandments"),
    ("P2-C3-00", "03-part-ii-the-commandments", "16-church-commandments-intro.md", "Part II — The Commandments", "Ch. III: The Six Commandments of the Church", "212–213", 13092, 13174, "part-02-commandments"),
    ("P2-C3-01", "03-part-ii-the-commandments", "17-church-cmd-01-mass-holydays.md", "Part II — The Commandments", "Church 1st Commandment: Sundays & Holydays", "213–217", 13175, 13364, "part-02-commandments"),
    ("P2-C3-02", "03-part-ii-the-commandments", "18-church-cmd-02-fast-abstinence.md", "Part II — The Commandments", "Church 2nd Commandment: Fasting & Abstinence", "217–221", 13365, 13553, "part-02-commandments"),
    ("P2-C3-03", "03-part-ii-the-commandments", "19-church-cmd-03-to-06.md", "Part II — The Commandments", "Church 3rd–6th Commandments: Confession, Easter Duty, Support & Marriage", "221–223", 13554, 13675, "part-02-commandments"),
    ("P2-C4-S1", "03-part-ii-the-commandments", "20-sin-in-general.md", "Part II — The Commandments", "Ch. IV §1: Sin in General", "223–226", 13676, 13829, "part-02-commandments"),
    ("P2-C4-S2", "03-part-ii-the-commandments", "21-sin-kinds-mortal-venial.md", "Part II — The Commandments", "Ch. IV §2: Different Kinds of Sin (Mortal & Venial)", "226–229", 13830, 13993, "part-02-commandments"),
    ("P2-C4-S3", "03-part-ii-the-commandments", "22-sin-capital-and-crying.md", "Part II — The Commandments", "Ch. IV §3: Capital Sins & Sins Against the Holy Ghost", "229–231", 13994, 14100, "part-02-commandments"),
    ("P2-C5-S1", "03-part-ii-the-commandments", "23-virtue.md", "Part II — The Commandments", "Ch. V §1: Virtue (Theological & Cardinal)", "231–236", 14101, 14360, "part-02-commandments"),
    ("P2-C5-S2", "03-part-ii-the-commandments", "24-christian-perfection.md", "Part II — The Commandments", "Ch. V §2: Christian Perfection", "236–241", 14361, 14628, "part-02-commandments"),
    # Part III: The Means of Grace
    ("P3-C1-S1", "04-part-iii-the-means-of-grace", "01-grace-of-assistance.md", "Part III — The Means of Grace", "Ch. I §1: Grace in General & Actual Grace", "242–244", 14629, 14774, "part-03-grace"),
    ("P3-C1-S2", "04-part-iii-the-commandments", "02-grace-of-sanctification.md", "Part III — The Means of Grace", "Ch. I §2: Sanctifying Grace & Justification", "244–249", 14775, 14998, "part-03-grace"),
    ("P3-C2-00", "04-part-iii-the-means-of-grace", "03-sacraments-in-general.md", "Part III — The Means of Grace", "Ch. II: The Sacraments in General", "249–252", 14999, 15150, "part-03-grace"),
    ("P3-C2-01", "04-part-iii-the-means-of-grace", "04-baptism.md", "Part III — The Means of Grace", "Sacrament I: Baptism", "252–257", 15151, 15435, "part-03-grace"),
    ("P3-C2-02", "04-part-iii-the-means-of-grace", "05-confirmation.md", "Part III — The Means of Grace", "Sacrament II: Confirmation", "257–261", 15436, 15658, "part-03-grace"),
    ("P3-C2-03A", "04-part-iii-the-means-of-grace", "06-eucharist-real-presence.md", "Part III — The Means of Grace", "Sacrament III §1: Real Presence in the Eucharist", "261–265", 15659, 15883, "part-03-grace"),
    ("P3-C2-03B", "04-part-iii-the-means-of-grace", "07-eucharist-holy-mass.md", "Part III — The Means of Grace", "Sacrament III §2: The Holy Sacrifice of the Mass", "265–272", 15884, 16214, "part-03-grace"),
    ("P3-C2-03C", "04-part-iii-the-means-of-grace", "08-eucharist-holy-communion.md", "Part III — The Means of Grace", "Sacrament III §3: Holy Communion", "272–279", 16215, 16590, "part-03-grace"),
    ("P3-C2-04A", "04-part-iii-the-means-of-grace", "09-penance-intro-examination.md", "Part III — The Means of Grace", "Sacrament IV §1: Penance & Examination of Conscience", "279–283", 16591, 16822, "part-03-grace"),
    ("P3-C2-04B", "04-part-iii-the-means-of-grace", "10-penance-contrition-resolution.md", "Part III — The Means of Grace", "Sacrament IV §2–3: Contrition & Resolution of Amendment", "283–288", 16823, 17070, "part-03-grace"),
    ("P3-C2-04C", "04-part-iii-the-means-of-grace", "11-penance-confession-satisfaction.md", "Part III — The Means of Grace", "Sacrament IV §4–5: Confession & Satisfaction", "288–295", 17071, 17431, "part-03-grace"),
    ("P3-C2-04D", "04-part-iii-the-means-of-grace", "12-penance-indulgences.md", "Part III — The Means of Grace", "Sacrament IV §6: Indulgences", "295–298", 17432, 17620, "part-03-grace"),
    ("P3-C2-05", "04-part-iii-the-means-of-grace", "13-extreme-unction.md", "Part III — The Means of Grace", "Sacrament V: Extreme Unction", "298–301", 17621, 17810, "part-03-grace"),
    ("P3-C2-06", "04-part-iii-the-means-of-grace", "14-holy-orders.md", "Part III — The Means of Grace", "Sacrament VI: Holy Orders", "301–304", 17811, 18000, "part-03-grace"),
    ("P3-C2-07", "04-part-iii-the-means-of-grace", "15-matrimony.md", "Part III — The Means of Grace", "Sacrament VII: Matrimony", "304–311", 18001, 18297, "part-03-grace"),
    ("P3-C3-S1", "04-part-iii-the-means-of-grace", "16-prayer-in-general.md", "Part III — The Means of Grace", "Ch. III §1–2: Prayer in General & Meditation", "311–315", 18298, 18540, "part-03-grace"),
    ("P3-C3-S3", "04-part-iii-the-means-of-grace", "17-lords-prayer.md", "Part III — The Means of Grace", "Ch. III §3: The Lord's Prayer", "315–319", 18541, 18732, "part-03-grace"),
    ("P3-C3-S4", "04-part-iii-the-means-of-grace", "18-angelical-salutation.md", "Part III — The Means of Grace", "Ch. III §4: The Angelical Salutation (Hail Mary)", "319–323", 18733, 18930, "part-03-grace"),
    ("P3-C4", "04-part-iii-the-means-of-grace", "19-sacramentals.md", "Part III — The Means of Grace", "Ch. IV: Sacramentals", "323–326", 18931, 19110, "part-03-grace"),
    ("P3-C5", "04-part-iii-the-means-of-grace", "20-religious-practices-ceremonies.md", "Part III — The Means of Grace", "Ch. V: Religious Practices and Ceremonies", "326–329", 19111, 19304, "part-03-grace"),
    ("REC-01", "05-recapitulation", "01-recapitulation.md", "Recapitulation", "Recapitulation of Christian Doctrine", "330", 19305, 19337, "part-03-grace"),
]


TERMINAL_PUNCT_RE = re.compile(r'[.!?»"\'\)\]:;”’]\s*$')


def parse_block_to_items(raw_lines, is_history=False):
    """Reflow OCR lines into paragraphs, bridging across page headers/numbers, and classify Q&A / Exam items."""
    paragraphs = []
    cur = []
    for raw in raw_lines:
        s = clean_ocr_line(raw)
        # Skip running headers and page numbers WITHOUT breaking the current paragraph buffer
        if is_running_header(s):
            continue
        if not s:
            if cur:
                paragraphs.append(" ".join(cur))
                cur = []
            continue
        # Join hyphenated line wraps
        if cur and cur[-1].endswith("-"):
            cur[-1] = cur[-1][:-1] + s
        else:
            cur.append(s)
    if cur:
        paragraphs.append(" ".join(cur))

    # Separate bottom-of-page Examination blocks in History so they don't split narrative paragraphs
    body_paras = []
    exam_paras = []
    for p in paragraphs:
        p = re.sub(r"\s+", " ", p).strip()
        if not p:
            continue
        if is_history and re.match(r"^\d+\.\s+", p) and "?" in p and p.count("?") >= 2:
            exam_paras.append(p)
        else:
            body_paras.append(p)

    # Stitch disconnected paragraphs (e.g. split across page breaks or exam blocks)
    stitched = []
    for p in body_paras:
        if (
            stitched
            and not TERMINAL_PUNCT_RE.search(stitched[-1])
            and p
            and p[0].islower()
        ):
            if stitched[-1].endswith("-"):
                stitched[-1] = stitched[-1][:-1] + p
            else:
                stitched[-1] = stitched[-1] + " " + p
        else:
            stitched.append(p)

    items = []
    for p in stitched:
        if p.startswith("Application.") or p.startswith("Application:"):
            items.append({"k": "app", "text": p})
        elif re.match(r"^\d+\.\s+.*\?(\s*\(.*\))?$", p):
            items.append({"k": "q", "text": p})
        elif re.match(r"^(§\s*\d+|Chapter\s+[IVX]+|PART\s+[IVX]+|The\s+\w+\s+Article|THE\s+\w+\s+COMMANDMENT)", p):
            items.append({"k": "sh", "text": p})
        else:
            if items and items[-1]["k"] == "q":
                items.append({"k": "a", "text": p})
            else:
                items.append({"k": "p", "text": p})

    for ep in exam_paras:
        items.append({"k": "exam", "text": ep})
    return items


def main():
    lines = SRC_TXT.read_text(encoding="utf-8", errors="replace").splitlines()
    corpus_dir = ROOT / "corpus"
    data_dir = ROOT / "data"
    content_dir = data_dir / "content"
    content_dir.mkdir(parents=True, exist_ok=True)

    # Fix typo in tuple dir for P3-C1-S2
    fixed_specs = []
    for spec in SECTIONS_SPEC:
        sid, subdir, fname, group, title, pages, start, end, chunk = spec
        if sid == "P3-C1-S2":
            subdir = "04-part-iii-the-means-of-grace"
        fixed_specs.append((sid, subdir, fname, group, title, pages, start, end, chunk))

    chunks = {
        "part-00-history": [],
        "part-01-faith": [],
        "part-02-commandments": [],
        "part-03-grace": [],
    }
    sections_meta = []
    total_words = 0
    total_qa = 0

    for sid, subdir, fname, group, title, pages, start, end, chunk in fixed_specs:
        slice_lines = lines[start - 1 : end]
        is_hist = subdir.startswith("01-history")
        items = parse_block_to_items(slice_lines, is_history=is_hist)
        q_count = sum(1 for it in items if it["k"] == "q")
        exam_count = sum(1 for it in items if it["k"] == "exam")
        word_count = sum(len(it["text"].split()) for it in items)
        total_words += word_count
        total_qa += q_count

        # Write Markdown to corpus/
        md_dir = corpus_dir / subdir
        md_dir.mkdir(parents=True, exist_ok=True)
        md_path = md_dir / fname
        md_lines = [
            f"# {title}",
            "",
            f"- **Section ID:** `{sid}`",
            f"- **Group:** {group}",
            f"- **Pages (6th American Ed., 1924):** {pages}",
            f"- **Questions:** {q_count} | **Words:** {word_count}",
            "",
            "---",
            "",
        ]
        for it in items:
            k, txt = it["k"], it["text"]
            if k == "sh":
                md_lines.append(f"## {txt}\n")
            elif k == "q":
                md_lines.append(f"### {txt}\n")
            elif k == "a":
                md_lines.append(f"**Answer:** {txt}\n")
            elif k == "app":
                md_lines.append(f"> *{txt}*\n")
            elif k == "exam":
                md_lines.append(f"- **Examination:** {txt}\n")
            else:
                md_lines.append(f"{txt}\n")
        md_path.write_text("\n".join(md_lines), encoding="utf-8")

        est_minutes = max(10, round(word_count / 160))
        sec_obj = {
            "id": sid,
            "group": group,
            "title": title,
            "pages": pages,
            "corpus_path": f"corpus/{subdir}/{fname}",
            "chunk": chunk,
            "items_count": len(items),
            "questions_count": q_count,
            "exam_count": exam_count,
            "words": word_count,
            "est_minutes": est_minutes,
        }
        sections_meta.append(sec_obj)
        chunks[chunk].append({
            "id": sid,
            "group": group,
            "title": title,
            "pages": pages,
            "items": items,
        })

    # Write sharded content JSONs
    for cname, cdata in chunks.items():
        out_p = content_dir / f"{cname}.json"
        out_p.write_text(json.dumps(cdata, ensure_ascii=False, indent=1), encoding="utf-8")
        sz_kb = out_p.stat().st_size / 1024
        print(f"Wrote {out_p.name}: {len(cdata)} sections, {sz_kb:.1f} KB")

    (data_dir / "sections.json").write_text(
        json.dumps(sections_meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    meta = {
        "work": "A Complete Catechism of the Catholic Religion",
        "author": "Rev. Joseph Deharbe, S.J.",
        "translator": "Rev. John Fander",
        "editors": ["Rev. James J. Fox, D.D.", "Rev. Thomas McMillan, C.S.P."],
        "edition": "Sixth American Edition, Conformed to the Codex Juris Canonici (New York: Schwartz, Kirwin & Fauss, 1924)",
        "imprimatur": "John M. Farley, Archbishop of New York (April 21, 1908)",
        "source_archive": "https://archive.org/details/completecatechis00deharich",
        "sections_total": len(sections_meta),
        "questions_total": total_qa,
        "words_total": total_words,
    }
    (data_dir / "catechism_meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (data_dir / "status.json").write_text(
        json.dumps(
            {
                "work": meta["work"],
                "sections_total": len(sections_meta),
                "questions_total": total_qa,
                "words_total": total_words,
                "collation_status": "Digitized & collated into structured Markdown + sharded <400 KB JSON chunks",
                "sections": [
                    {
                        "id": s["id"],
                        "group": s["group"],
                        "title": s["title"],
                        "pages": s["pages"],
                        "questions": s["questions_count"],
                        "words": s["words"],
                        "status": "Collated",
                    }
                    for s in sections_meta
                ],
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Total sections: {len(sections_meta)}, Total Qs: {total_qa}, Total words: {total_words}")


if __name__ == "__main__":
    main()
