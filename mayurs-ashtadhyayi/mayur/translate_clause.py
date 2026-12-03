"""Clause rendering (verbs, their arguments, adjuncts) for the template renderer: a mixin of
``translate_core._Renderer``, which supplies the noun-phrase methods and the word tables."""

from __future__ import annotations

from typing import Optional

from . import bridge, english
from .karaka_rules import GATI_AKARMAKA
from .translate_words import (PLACE_ADVERBS, TIME_PHRASES, TO_OBJECT, WITH_LEMMAS, adverb, is_motion,
                              is_question_lemma)

Piece = tuple[str, Optional[int], str]
_CONNECTIVES = {"and", "but", "or", "then", "now", "thus", "if", "when", "so", "as"}
_NEGATIONS = {"not", "no"}
_PAST = {"लिट्", "लङ्", "लुङ्"}
_PASSIVE = {"कर्मणि", "भावे"}
_PP_STARTS = frozenset({"to", "in", "at", "on", "from", "as", "by", "with", "for", "into", "toward", "towards"})


def _p(text: str, idx: Optional[int] = None, sep: str = " ") -> Piece:
    return (text, idx, sep)


class ClauseMixin:
    def nonfinite(self, i: int, mode: str) -> list[Piece]:
        self.used.add(i)
        w = self.words[i]
        g = self.text(i)
        if w.morph is None or (w.arsha and not w.gloss):
            word = g
        elif mode == "to":
            word = "to " + g
        else:  # the 2nd, 3rd... absolutive is bare: "having said X and released Y"
            word = english.perfect(g, bare=mode == "bare")
        return [_p(word, i)] + self.tail(i)

    def absolutives(self, ks: list[int]) -> list[Piece]:
        """Absolutives of one verb: one "having", the rest joined by "and" ("having said thus and released the bow")."""
        out: list[Piece] = []
        todo = [k for k in ks if k not in self.used]
        for n, k in enumerate(todo):
            if n:
                last = n == len(todo) - 1
                out.append(_p("and", None, " ") if last else _p(",", None, ""))
            out += self.nonfinite(k, "bare" if n else "having")
        return out

    def tail(self, v: int) -> list[Piece]:
        out: list[Piece] = []
        kids = self.children.get(v, [])
        prior = [c for c in kids if self.role(c) == "पूर्वकालक्रिया"]
        for k in [c for c in kids if self.role(c) in ("कर्म", "विधेय")] + [c for c in kids if self.role(c) not in ("कर्म", "विधेय")]:
            r = self.role(k)  # the object comes first: "having killed Vālin in battle"
            if r == "अव्यय":
                out = self.np(k) + out
            elif r == "कर्म" or r == "विधेय":
                out += self._object(v, k, is_motion(self.text(v)))
            elif r == "तुमर्थ":
                out += self.nonfinite(k, "to")
            elif r == "पूर्वकालक्रिया":
                if k == prior[0]:
                    out = self.absolutives(prior) + out
            else:
                out += self.case_phrase(k)
        return out

    def goal_object(self, v: int, objs: list[int]) -> Optional[int]:
        """माम् ज्योतिस् गमय: of the two objects of a causative of going (1.4.52), the one that is the goal.
        The person spoken of by अस्मद्/युष्मद् is the one made to go; else the first in the text is taken so."""
        m = self.words[v].morph
        if m is None or len(objs) != 2 or not m.root or not bridge.is_causative(m) \
                or bridge.base_root(m) not in GATI_AKARMAKA:
            return None
        personal = [k for k in objs if self.words[k].morph and self.words[k].morph.lemma in ("अस्मद्", "युष्मद्")]
        made_to_go = personal[0] if len(personal) == 1 else min(objs)
        return next(k for k in objs if k != made_to_go)

    def _object(self, v: int, k: int, motion: bool) -> list[Piece]:
        """An object with the preposition its verb needs: went *to* the forest, bows *to* the guru."""
        km = self.words[k].morph
        verb = self.text(v).lower().split()
        if verb and verb[-1] in ("to", "into", "towards", "toward"):
            return self.np(k)  # the verb's own gloss already ends in the preposition ("come to")
        to = self.role(k) == "कर्म" and (
            (motion and not (km and english.is_pronoun(km.lemma)))
            or (bool(verb) and verb[0] in TO_OBJECT and (verb[0] == "bow" or (km and english.is_pronoun(km.lemma))
                                                         or self.words[k].gloss[:1].isupper())))
        body = self.np(k)
        lead = 1 if body and body[0][1] is not None and body[0][0] in _CONNECTIVES else 0
        return body[:lead] + ([_p("to")] if to else []) + body[lead:]  # "and to Rāma", never "to and Rāma"

    def opening_participle(self, k: int) -> bool:
        """A present participle in the nominative hung on the verb opens the clause with its own object:
        हर्षं जनयन् ननाद "producing joy, he roared"."""
        m = self.words[k].morph
        return (self.role(k) == "विशेषण" and m is not None and m.kind == "subanta" and m.krt in ("शतृ", "शानच्")
                and m.vibhakti == "प्रथमा" and k not in self.used)

    def place_adverbs(self, adv: list[Piece], tail: list[Piece], args: list[int], keep: bool):
        """(fronted, mid, final) adverbs: तत्र / अत्र "there" / "here" open the clause ("there the gods
        approach"), or close it when it is a relative clause ("who is caught there")."""
        place = [p for p in adv if p[0] in PLACE_ADVERBS]
        if not place or keep:
            return [], adv, tail
        mid = [p for p in adv if p not in place]
        words = args + [c for k in args for c in self.children.get(k, []) if self.role(c) == "विशेषण"]
        if any(self.words[k].morph is not None and self.words[k].morph.lemma == "यद्" for k in words):
            return [], mid, tail + place
        return place, mid, tail

    def adverb_piece(self, k: int, g: str, negated: bool) -> tuple[Piece, bool]:
        """An adverb of the verb, and True when it closes the clause: न ... क्वचिद् "not ... anywhere", or a
        phrase that is a preposition and its noun ("to the south", "as before")."""
        npi = self.npi_adverb(k) if negated else None
        text = npi[0] if npi else g
        return _p(text, k), bool(npi and npi[1]) or (" " in text and text.split()[0] in _PP_STARTS)

    def subject_pieces(self, v: int, subj: list[int], objs: list[int], rest: list[int], flags: tuple):
        """(subject phrase, gapped partners, predicates that follow an infinitive of "be"); the subject's other
        predicates join ``objs``. ``flags`` = (let, passive, negation, negation moved onto the subject)."""
        let, passive, neg, no_subject = flags
        m = self.words[v].morph
        if let:
            self.acc.update(subj)
        gap = self.gapped(subj) if not (let or passive) else []  # "X should be A, and Y B"
        be_to = self.be_infinitive(rest)
        spieces: list[Piece] = []
        be_preds: list[int] = []  # भवितुम् अर्हति + the subject's predicate: "deserves to be distinguished"
        for k in [s for s in subj if s not in self.used]:
            preds = [c for c in self.children.get(k, []) if self.role(c) == "विधेय" and c not in self.used]
            spieces += self.np(k, [c for c in self.children.get(k, []) if c not in preds])
            (objs if be_to is None else be_preds).extend(preds)
        if no_subject:
            spieces = self.no_phrase(neg, spieces)
        if not subj and m is not None and v not in self.shared and not ((m.lakara == "लोट्" or self.prohibition(v, neg))
                                                                       and m.purusha == "मध्यमपुरुष"):
            if m.kind == "tinanta":
                spieces = [_p(english.supplied_subject(m.purusha, m.vacana, accusative=let))]
        return spieces, gap, be_preds

    def be_infinitive(self, rest: list[int]) -> Optional[int]:
        return next((k for k in rest if self.role(k) == "तुमर्थ" and self.text(k) in ("be", "become")), None)

    def adjunct_pieces(self, v: int, objs: list[int], agent: list[int], rest: list[int], motion: bool,
                       be_preds: list[int]) -> list[Piece]:
        """Objects (a list of three or more joined by commas), agents, then the other arguments; an infinitive
        that completes the verb (अर्हति भवितुम्) comes first, one of purpose (after an object or a verb of going)
        last."""
        goal = self.goal_object(v, objs)
        post = self.listed([self._object(v, k, motion or k == goal) for k in sorted(objs, key=lambda k: k == goal)])
        for k in agent:
            post += [_p("by")] + self.np(k)
        be_to = self.be_infinitive(rest)
        complement = not objs and not motion
        for k in sorted(rest, key=lambda k: not complement or self.role(k) != "तुमर्थ"):
            if self.role(k) == "अधिकरण" and self.text(v).lower().split()[:1] == ["enter"]:
                post += self.np(k)  # enters the mouth, not "enters in the mouth"
                continue
            post += self.nonfinite(k, "to") if self.role(k) == "तुमर्थ" else self.case_phrase(k)
            post += [x for c in be_preds for x in self.np(c)] if k == be_to else []
        return post

    def clause_core(self, v: int, keep_conn: bool = True) -> list[Piece]:
        self.used.add(v)
        m = self.words[v].morph
        passive = m is not None and (m.prayoga or "") in _PASSIVE
        kta = m is not None and m.kind == "subanta" and m.krt == "क्त"
        voc, conn, adv, after_verb, tail_adv = [], [], [], [], []
        subj: list[int] = []
        agent: list[int] = []
        objs: list[int] = []
        rest: list[int] = []
        neg: Optional[int] = None
        q: Optional[int] = None  # किम् asking about the clause (translate_question)
        motion = is_motion(self.text(v)) and m is not None
        if kta:  # a past participle as the verb: passive with an agent, active for motion or no object (3.4.72)
            passive = self.kta_passive(v)
        negated = any(self.is_negation(k) for k in self.children.get(v, []))
        for k in self.children.get(v, []):
            r = self.role(k)
            km = self.words[k].morph
            if r == "सम्बोधन":
                voc += [_p("O")] + self.np(k) + [_p(",", None, "")]
            elif r == "अव्यय":
                g = self.text(k)
                if g in _NEGATIONS and neg is None:
                    neg = k
                    self.used.add(k)
                elif q is None and self.question_particle(v, k):
                    q = k
                elif g in _CONNECTIVES:
                    self.used.add(k)
                    if (keep_conn or g not in ("and", "or")) and g not in [c[0] for c in conn]:  # (a first clause's
                        conn.append(_p(g, k))  # 'and' would dangle; two च joined up to one clause say one 'and')
                elif g in TIME_PHRASES:
                    self.used.add(k)
                    tail_adv.append(_p(TIME_PHRASES[g], k))
                elif km is not None and km.lemma in WITH_LEMMAS:
                    tail_adv += self.np(k)  # सह / विना with its dependent: "with Sītā"
                elif km is not None and km.kind == "subanta" and not km.vibhakti == "सम्बोधन":
                    self.used.add(k)
                    after_verb.append(_p(adverb(g), k))  # an adverbial adjective: quick -> quickly
                else:
                    self.used.add(k)
                    piece, late = self.adverb_piece(k, g, negated)
                    (tail_adv if late else adv).append(piece)
            elif r == "कर्ता":
                (agent if passive and km and km.vibhakti == "तृतीया" else subj).append(k)
            elif r in ("कर्म", "विधेय"):
                objs.append(k)
            else:
                rest.append(k)
        if passive and not subj:
            subj, objs = objs, []
        no_subject = (neg is not None and m is not None and m.kind == "tinanta" and (m.lakara or "लट्") != "लोट्"
                      and not self.prohibition(v, neg) and self.negative_subject(subj))  # "no one surpasses"
        if neg is not None and not no_subject:
            self.negative_objects(objs)  # "does not see anything"
        vpieces, let = self.verb(v, None if no_subject else neg)
        if kta and passive and vpieces:
            plural = bool(subj) and (self.words[subj[0]].morph or m).vacana in ("बहुवचन", "द्विवचन")
            txt = ("were " if plural else "was ") + english.participle(self.text(v))
            vpieces = ([_p(txt, v)] if neg is None else [_p("was" if not plural else "were", v), _p("not", neg),
                                                          _p(english.participle(self.text(v)))])
        elif kta and not passive and vpieces:
            plural = bool(subj) and (self.words[subj[0]].morph or m).vacana in ("बहुवचन", "द्विवचन")
            vpieces = self.kta_active(v, neg, plural)
        self.used.add(neg) if neg is not None else None
        spieces, gap, be_preds = self.subject_pieces(v, subj, objs, rest, (let, passive or kta, neg, no_subject))
        prior = [k for k in rest if self.role(k) == "पूर्वकालक्रिया"]
        pre = self.absolutives(prior)
        for k in [k for k in rest if self.opening_participle(k)]:
            pre += ([_p(",", None, "")] if pre else []) + self.np(k)
            prior.append(k)
        wh = next((k for k in objs if self.words[k].morph and is_question_lemma(self.words[k].morph.lemma)), None)
        ask = (wh is not None and m is not None and m.kind == "tinanta" and neg is None and not let and not passive
               and (m.lakara or "लट्") in ("लट्", "लङ्", "लिट्", "लुङ्", "लृट्", "लुट्", "विधिलिङ्")
               and self.text(v).split()[:1] not in (["be"], ["is"]))  # never "what does he be able?"
        if ask:
            objs = [k for k in objs if k != wh]
        post = self.adjunct_pieces(v, objs, agent, [k for k in rest if k not in prior], motion, be_preds)
        front, adv, tail_adv = self.place_adverbs(adv, tail_adv, subj + objs, ask or let)
        conn = conn + front
        post = after_verb + post + tail_adv + gap
        if q is not None and not let:  # किं न बिभेषि "do [you] not fear?"
            return voc + conn + self.question(v, q, neg, (spieces, adv, pre, post))
        if ask:  # "what did they do?": question word, auxiliary, subject, bare verb
            return voc + conn + self.wh_question(v, wh, (spieces, adv, pre, post))
        existential = (subj and self.text(v) in ("be", "is", "are") and min(subj) > v and not let and not passive
                       and not any(self.role(k) == "विधेय" for k in objs))
        if existential:  # a sentence-initial अस्ति: "There is a tree on the bank"
            return voc + conn + [_p("there")] + vpieces + spieces + adv + pre + post
        if pre and not let:  # an absolutive clause comes first: "Having gone to the village, he eats"
            return voc + conn + pre + [_p(",", None, "")] + spieces + adv + vpieces + post
        head = [_p("let")] + spieces + adv + pre + vpieces if let else spieces + adv + pre + vpieces
        return voc + conn + head + post
