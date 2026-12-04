"""The Aṣṭādhyāyī rules of the kāraka engine, in Devanagari.

Each rule: number, text (as in vidyut's sūtrapāṭha, checked by tests/test_karaka.py), what it
does (``kind``), the role it defines or the case it assigns, and the condition under which the
engine applies it. Lexical classes the rules name by meaning (भीत्रार्थ, रुच्यर्थ, गत्यर्थ ...) are
listed below as small root sets; they are lists, not rules, and say so.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

# kinds
ADHIKARA = "अधिकार"
SANJNA = "कारकसञ्ज्ञा"
VIBHAKTI = "विभक्ति"
UPAPADA = "उपपदविभक्ति"
ABHIHITA = "अभिहित"  # what a suffix itself expresses
PURUSHA = "पुरुष"
VACANA = "वचन"
KRT = "कृत्"


@dataclass(frozen=True)
class Rule:
    number: str
    text: str
    kind: str
    role: Optional[str] = None
    vibhakti: Optional[str] = None
    condition: str = ""


_R = [
    Rule("1.4.23", "कारके", ADHIKARA, condition="कारकसञ्ज्ञाधिकारः"),
    Rule("1.4.24", "ध्रुवमपायेऽपादानम्", SANJNA, "अपादान", condition="अपायेऽवधिः"),
    Rule("1.4.25", "भीत्रार्थानां भयहेतुः", SANJNA, "अपादान", condition="भीत्रार्थधातुः"),
    Rule("1.4.27", "वारणार्थानामीप्सितः", SANJNA, "अपादान", condition="वारणार्थधातुः"),
    Rule("1.4.29", "आख्यातोपयोगे", SANJNA, "अपादान", condition="नियमपूर्वकविद्याग्रहणे वक्ता"),
    Rule("1.4.32", "कर्मणा यमभिप्रैति स सम्प्रदानम्", SANJNA, "सम्प्रदान"),
    Rule("1.4.33", "रुच्यर्थानां प्रीयमाणः", SANJNA, "सम्प्रदान", condition="रुच्यर्थधातुः"),
    Rule("1.4.37", "क्रुधद्रुहेर्ष्याऽसूयार्थानां यं प्रति कोपः", SANJNA, "सम्प्रदान", condition="क्रुधाद्यर्थधातुः"),
    Rule("1.4.42", "साधकतमं करणम्", SANJNA, "करण"),
    Rule("1.4.45", "आधारोऽधिकरणम्", SANJNA, "अधिकरण"),
    Rule("1.4.46", "अधिशीङ्स्थाऽऽसां कर्म", SANJNA, "कर्म", condition="अधिपूर्वाः शीङ्स्थासः"),
    Rule("1.4.49", "कर्तुरीप्सिततमं कर्म", SANJNA, "कर्म"),
    Rule("1.4.51", "अकथितं च", SANJNA, "कर्म", condition="द्विकर्मकधातुः"),
    Rule("1.4.52", "गतिबुद्धिप्रत्यवसानार्थशब्दकर्माकर्मकाणामणि कर्ता स णौ", SANJNA, "कर्म",
         condition="णिजन्ते; णिच् मोर्फे न लक्ष्यते, अतः न प्रयुक्तम्"),
    Rule("1.4.54", "स्वतन्त्रः कर्ता", SANJNA, "कर्ता"),
    Rule("1.4.55", "तत्प्रयोजको हेतुश्च", SANJNA, "कर्ता",
         condition="णिजन्ते; णिच् मोर्फे न लक्ष्यते, अतः न प्रयुक्तम्"),
    Rule("1.4.90", "लक्षणेत्थम्भूताख्यानभागवीप्सासु प्रतिपर्यनवः", SANJNA, None,
         condition="कर्मप्रवचनीयसञ्ज्ञा: प्रति परि अनु लक्षणादिषु"),
    Rule("1.4.21", "बहुषु बहुवचनम्", VACANA, vibhakti=None, condition="बहुवचनम्"),
    Rule("1.4.22", "द्व्येकयोर्द्विवचनैकवचने", VACANA, condition="एकवचनं द्विवचनं वा"),
    Rule("1.4.105", "युष्मद्युपपदे समानाधिकरणे स्थानिन्यपि मध्यमः", PURUSHA, condition="युष्मद्"),
    Rule("1.4.107", "अस्मद्युत्तमः", PURUSHA, condition="अस्मद्"),
    Rule("1.4.108", "शेषे प्रथमः", PURUSHA, condition="अन्यत्"),
    Rule("2.3.1", "अनभिहिते", ADHIKARA, condition="अनुक्ते कारके विभक्तिः"),
    Rule("2.3.2", "कर्मणि द्वितीया", VIBHAKTI, "कर्म", "द्वितीया"),
    Rule("2.3.4", "अन्तराऽन्तरेण युक्ते", UPAPADA, "सम्बन्ध", "द्वितीया", "अन्तरा अन्तरेण"),
    Rule("2.3.5", "कालाध्वनोरत्यन्तसंयोगे", VIBHAKTI, "अधिकरण", "द्वितीया", "कालवाची अध्ववाची"),
    # the reference marks this accusative कर्म of प्रति (its convention); by 2.3.8 it is an उपपदविभक्ति, no kāraka
    Rule("2.3.8", "कर्मप्रवचनीययुक्ते द्वितीया", UPAPADA, "कर्म", "द्वितीया", "कर्मप्रवचनीयेन युक्ते"),
    Rule("2.3.13", "चतुर्थी सम्प्रदाने", VIBHAKTI, "सम्प्रदान", "चतुर्थी"),
    Rule("2.3.16", "नमःस्वस्तिस्वाहास्वधालम्वषड्योगाच्च", UPAPADA, "सम्बन्ध", "चतुर्थी",
         "नमस् स्वस्ति स्वाहा स्वधा अलम् वषट्"),
    Rule("2.3.18", "कर्तृकरणयोस्तृतीया", VIBHAKTI, "कर्ता", "तृतीया", "अनभिहिते कर्तरि करणे च"),
    Rule("2.3.19", "सहयुक्तेऽप्रधाने", UPAPADA, "सम्बन्ध", "तृतीया", "सह साकम् सार्धम्"),
    Rule("2.3.28", "अपादाने पञ्चमी", VIBHAKTI, "अपादान", "पञ्चमी"),
    Rule("2.3.29", "अन्यारादितरर्तेदिक्छब्दाञ्चूत्तरपदाजाहियुक्ते", UPAPADA, "सम्बन्ध", "पञ्चमी",
         "अन्य आरात् इतर ऋते दिक्शब्दः"),
    Rule("2.3.32", "पृथग्विनानानाभिस्तृतीयाऽन्यतरस्याम्", UPAPADA, "सम्बन्ध", "तृतीया", "पृथक् विना नाना"),
    Rule("2.3.36", "सप्तम्यधिकरणे च", VIBHAKTI, "अधिकरण", "सप्तमी"),
    Rule("2.3.37", "यस्य च भावेन भावलक्षणम्", VIBHAKTI, "भावलक्षण", "सप्तमी", "भावलक्षणम्: कृदन्तेन समानाधिकरणम्"),
    Rule("2.3.38", "षष्ठी चानादरे", VIBHAKTI, "भावलक्षण", "षष्ठी", "अनादरे भावलक्षणम्"),
    Rule("2.3.46", "प्रातिपदिकार्थलिङ्गपरिमाणवचनमात्रे प्रथमा", VIBHAKTI, None, "प्रथमा", "अभिहिते कारके, विधेये"),
    Rule("2.3.47", "सम्बोधने च", VIBHAKTI, "सम्बोधन", "सम्बोधन"),
    Rule("2.3.50", "षष्ठी शेषे", VIBHAKTI, "सम्बन्ध", "षष्ठी"),
    Rule("2.3.65", "कर्तृकर्मणोः कृति", VIBHAKTI, None, "षष्ठी", "कृदन्ते शासके कर्ता कर्म वा"),
    Rule("2.3.67", "क्तस्य च वर्तमाने", VIBHAKTI, "कर्ता", "षष्ठी", "वर्तमाने क्तः"),
    Rule("2.3.69", "न लोकाव्ययनिष्ठाखलर्थतृनाम्", VIBHAKTI, None, None,
         "लादेशे अव्यये निष्ठायां खलर्थे तृनि च षष्ठीनिषेधः"),
    Rule("2.3.72", "तुल्यार्थैरतुलोपमाभ्यां तृतीयाऽन्यतरस्याम्", UPAPADA, "सम्बन्ध", "तृतीया",
         "तुल्य सदृश सम; पक्षे षष्ठी"),
    Rule("3.4.67", "कर्तरि कृत्", ABHIHITA, "कर्ता", condition="कृत् कर्तरि"),
    Rule("3.4.69", "लः कर्मणि च भावे चाकर्मकेभ्यः", ABHIHITA, "कर्ता", condition="लकारः कर्तरि कर्मणि भावे"),
    Rule("3.4.70", "तयोरेव कृत्यक्तखलर्थाः", ABHIHITA, "कर्म", condition="कृत्याः क्तः खलर्थाः भावकर्मणोः"),
    Rule("3.4.71", "आदिकर्मणि क्तः कर्तरि च", ABHIHITA, "कर्ता", condition="आदिकर्मणि क्तः"),
    Rule("3.4.72", "गत्यर्थाकर्मकश्लिषशीङ्स्थाऽऽसवसजनरुहजीर्यतिभ्यश्च", ABHIHITA, "कर्ता",
         condition="गत्यर्थाकर्मकादिभ्यः क्तः कर्तरि"),
    Rule("3.4.21", "समानकर्तृकयोः पूर्वकाले", KRT, "पूर्वकालक्रिया", condition="क्त्वा, समानकर्तृकः"),
    Rule("3.3.10", "तुमुन्ण्वुलौ क्रियायां क्रियार्थायाम्", KRT, "तुमर्थ", condition="क्रियार्था क्रिया"),
    Rule("3.3.158", "समानकर्तृकेषु तुमुन्", KRT, "तुमर्थ", condition="इच्छार्थे समानकर्तृके"),
]

RULES: dict[str, Rule] = {r.number: r for r in _R}

# Lexical classes named by meaning in the rules above (lists, not rules).
BHI_ARTHA = frozenset({"भी", "त्रस्", "विज्", "उद्विज्", "शङ्क्"})  # 1.4.25
VARANA_ARTHA = frozenset({"वारि", "वृ"})  # 1.4.27 (with नि/वि: निवारयति)
RUCI_ARTHA = frozenset({"रुच्", "स्वद्"})  # 1.4.33
KRUDHA_ARTHA = frozenset({"क्रुध्", "द्रुह्", "ईर्ष्य्", "असूय्"})  # 1.4.37
ADHI_SHI = frozenset({"शी", "स्था", "आस्"})  # 1.4.46 with अधि
DVIKARMAKA = frozenset({"दुह्", "याच्", "पच्", "दण्ड्", "रुध्", "प्रच्छ्", "चि", "ब्रू", "शास्", "जि", "मथ्",
                        "मुष्", "नी", "हृ", "कृष्", "वह्",
                        "वच्"})  # 1.4.51 (the traditional list); वच् as the substitute of ब्रू (2.4.53 ब्रुवो वचिः): उवाच, उक्त
# 1.4.52: roots of going, knowing, eating, of sound as object, and intransitives, whose agent is कर्म in the causative
# (दृश् by the vārttika दृशेश्च). The list names the roots; whether a form is causative is read from its lemma.
NAU_KARMA = frozenset({"गम्", "या", "इ", "चर्", "सृ", "धाव्", "व्रज्", "पत्", "क्रम्", "आप्", "बुध्", "विद्", "ज्ञा", "भुज्",
                       "अश्", "पा", "पठ्", "श्रु", "वच्", "दृश्", "स्था", "आस्", "शी", "भू", "वस्", "जीव्", "नश्", "रुह्"})
# 3.4.72: गत्यर्थ and the named akarmaka roots whose क्त may express the agent.
GATI_AKARMAKA = frozenset({"गम्", "या", "इ", "चर्", "सृ", "धाव्", "व्रज्", "पत्", "श्लिष्", "शी", "स्था", "आस्",
                           "वस्", "जन्", "रुह्", "जॄ", "भू", "अस्", "वृत्", "जीव्", "मृ", "सद्", "प्लु", "क्रम्",
                           "आप्", "प्र-आप्", "स्वप्", "नश्", "पद्", "उद्-पद्"})
KALA_ADHVA = frozenset({"मास", "वर्ष", "संवत्सर", "दिवस", "अहन्", "रात्रि", "क्रोश", "योजन", "क्षण", "मुहूर्त",
                        "अहोरात्र", "वत्सर", "ऋतु"})  # 2.3.5

# Upapada words → (case, rules).  Matched on the governing word's lemma or form.
UPAPADA_WORDS: dict[str, tuple[str, tuple[str, ...]]] = {
    **{w: ("चतुर्थी", ("2.3.16",)) for w in ("नमस्", "स्वस्ति", "स्वाहा", "स्वधा", "अलम्", "वषट्")},
    **{w: ("तृतीया", ("2.3.19",)) for w in ("सह", "साकम्", "सार्धम्", "समम्")},
    **{w: ("पञ्चमी", ("2.3.29",)) for w in ("अन्य", "आरात्", "इतर", "ऋते", "प्राक्", "प्रत्यक्", "उदक्")},
    **{w: ("द्वितीया", ("2.3.4",)) for w in ("अन्तरा", "अन्तरेण")},
}
SEPARATION = frozenset({"पृथक्", "विना", "नाना"})  # 2.3.32: तृतीया, optionally पञ्चमी
# 1.4.90 (प्रति, अनु as separate words after their noun: वालिवधम् प्रति 'concerning the slaying of Vālin'):
# they take the द्वितीया (2.3.8); a list of the two words that stand so in the epics, not a rule
KARMAPRAVACANIYA = frozenset({"प्रति", "अनु"})
SIMILAR = frozenset({"तुल्य", "सदृश", "सम", "समान"})  # 2.3.72: तृतीया or षष्ठी


def rule(number: str) -> Rule:
    return RULES[number]
