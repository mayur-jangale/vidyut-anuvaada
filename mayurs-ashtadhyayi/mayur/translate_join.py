"""Sentence-level joins of the template renderer (a mixin of ``translate_core._Renderer``): the locative
absolute, relative-correlative pairs (यः ... सः "he who ..."), यदा ... तदा "when ..., then ...", and direct
speech with इति (the clause is quoted, the verb of saying stays outside)."""

from __future__ import annotations

from . import english
from .translate_words import CORRELATIVES, SAYING, SUBORDINATORS

Piece = tuple[str, "int | None", str]
_PAST = {"लिट्", "लङ्", "लुङ्"}
_SUPPLIED = frozenset({"[he]", "[she]", "[they]"})


def _p(text: str, idx=None, sep: str = " ") -> Piece:
    return (text, idx, sep)


class JoinMixin:
    def lemma_at(self, idx) -> str:
        m = self.words[idx].morph if idx is not None else None
        return m.lemma if m is not None else ""

    def clause(self, v: int, keep_conn: bool = True) -> list[Piece]:
        """The clause of verb ``v``; a locative absolute ("when Rāma had gone,") opens it."""
        kids = self.children.get(v, [])
        absolute = [k for k in kids if self.role(k) == "भावलक्षण" and k not in self.used and self.participle_of(k)]
        pre: list[Piece] = []
        if absolute:
            self.children[v] = [k for k in kids if k not in absolute]
            for k in absolute:
                pre += self.locative_absolute(k, v)
        out = self.clause_core(v, keep_conn)
        if absolute:
            self.children[v] = kids
        lead = 0
        while lead < len(out) and out[lead][1] is not None and self.role(out[lead][1]) == "अव्यय" \
                and out[lead][0] in ("and", "but", "or", "then", "now"):
            lead += 1
        return out[:lead] + pre + out[lead:]

    def participle_of(self, k: int):
        for c in self.children.get(k, []):
            m = self.words[c].morph
            if self.role(c) == "विशेषण" and m is not None and m.krt in ("क्त", "शतृ", "शानच्", "क्तवतु") and c not in self.used:
                return c
        return None

    def locative_absolute(self, k: int, v: int) -> list[Piece]:
        c = self.participle_of(k)
        self.used.add(c)
        vm = self.words[v].morph
        past_main = vm is not None and vm.lakara in _PAST
        g = self.text(c)
        if self.words[c].morph.krt in ("क्त", "क्तवतु"):
            text = ("had " if past_main else "has ") + english.participle(g)
        else:
            text = ("was " if past_main else "is ") + english.present_participle(g)
        return [_p("when")] + self.np(k, [x for x in self.children.get(k, []) if x != c]) + [_p(text, c)] + self.tail(c) + [_p(",", None, "")]

    # ---- joins ---------------------------------------------------------------------
    def quote_of(self, v: int):
        return next((k for k in self.children.get(v, []) if self.role(k) == "अव्यय" and self.lemma_at(k) == "इति"), None)

    def join_clauses(self, items: list[tuple[int, list[Piece]]]) -> list[Piece]:
        quoted = [it for it in items if self.quote_of(it[0]) is not None]
        if quoted and len(items) > 1:
            q = quoted[0]
            rest = [it for it in items if it is not q]
            near = [it for it in rest if (self.text(it[0]).lower().split() or [""])[0] in SAYING] or rest
            main = min(near, key=lambda it: abs(self.pos[it[0]] - self.pos[q[0]]))
            merged = (main[0], main[1] + [_p(",", None, ""), _p("“", None, " ")] + self.tidy_quote(q[1])
                      + [_p(".”", None, "")])
            rest = [merged if it is main else it for it in rest]
            return self.join_clauses(rest) if len(rest) > 1 else list(rest[0][1])
        out: list[Piece] = []
        for n, (v, cl) in enumerate(items):
            cl = list(cl)
            embedded = self.embed_relative(out, cl, items[0][0], v) if n == 1 else None
            if embedded is not None:
                out = embedded
                continue
            if n and v not in self.shared:  # "danced and roared": one subject, no semicolon
                sep = self.correlate(out, cl, items[n - 1][0], v)
                if sep is not None:
                    out.append(sep)
            out += cl
        return out

    def embed_relative(self, rel_clause: list[Piece], cl: list[Piece], pv: int, v: int):
        """ये ... बभूवुः ... तान् ददर्श: a relative clause hung on verb ``v`` whose correlative is an object or
        oblique of ``v`` follows that correlative: "saw ... them, who were the king's ministers"; else None."""
        rel = next((p[1] for p in rel_clause if self.lemma_at(p[1]) == "यद्"), None)
        if rel is None:
            return None
        rm = self.words[rel].morph
        tad = next((x for x, p in enumerate(cl) if p[1] is not None and self.lemma_at(p[1]) == "तद्"
                    and self.role(p[1]) not in ("कर्ता", "विशेषण") and not self.words[p[1]].in_compound
                    and self.words[p[1]].morph.vibhakti != "प्रथमा"  # (a passive's subject leads instead)
                    and (self.words[p[1]].morph.linga, self.words[p[1]].morph.vacana) == (rm.linga, rm.vacana)), None)
        h = self.words[pv].head  # the relative clause hangs on the verb or on the correlative itself
        if tad is None or h is None or not 0 <= h < len(self.words) or self.clause_verb(rel) != pv:
            return None
        if self.clause_verb(self.resolve(h)) != v:
            return None
        return cl[:tad + 1] + [_p(",", None, "")] + rel_clause + [_p(",", None, "")] + cl[tad + 1:]

    def correlate(self, out: list[Piece], cl: list[Piece], pv: int, v: int):
        """The separator between the clause so far (``out``, last verb ``pv``) and clause ``cl`` of verb ``v``;
        a correlative or supplied subject of ``cl`` moves before the relative pronoun of ``out``."""
        rel = next((x for x, p in enumerate(out) if self.lemma_at(p[1]) == "यद्"), None)
        tad = next((x for x, p in enumerate(cl) if p[1] is not None and self.lemma_at(p[1]) == "तद्"
                    and self.role(p[1]) != "विशेषण" and not self.words[p[1]].in_compound), None)
        adjectival = rel is not None and self.role(out[rel][1]) == "विशेषण"  # "the man who ...": stays after its noun
        if adjectival and tad is not None:
            return _p(",", None, "")  # "The man who gives up his body, he attains greatness"
        if rel is not None and tad is not None:  # "he who reads, obtains ...": the correlative leads
            piece = cl.pop(tad)
            out[rel:rel] = [(piece[0], piece[1], " ")]
            if tad == 0 and cl:
                cl[0] = (cl[0][0], cl[0][1], " ")
            return _p(",", None, "")
        sub = next((x for x, p in enumerate(cl) if p[1] is None and p[0] in _SUPPLIED), None)
        if rel is not None and sub is not None and self.role(out[rel][1]) == "कर्ता" and out[rel][0] == "who" \
                and self.words[out[rel][1]].head == pv and self.words[pv].head == v:
            out[rel:rel] = [cl.pop(sub)]  # यः पठेत् ... प्रमुच्यते "[he] who should read ... is released"
            return None
        if self.opens_with(out, SUBORDINATORS) and self.opens_with(cl, CORRELATIVES):
            return _p(",", None, "")
        return _p(";", None, "")

    def opens_with(self, pieces: list[Piece], words) -> bool:
        for t, idx, _ in pieces:
            if idx is not None and self.role(idx) == "अव्यय" and t in words:
                return True
            if t in ("O", ","):
                continue
            return False
        return False

    def tidy_quote(self, pieces: list[Piece]) -> list[Piece]:
        pieces = [p for p in pieces if p[0] not in ("thus",) or p[1] is None]
        while pieces and pieces[-1][0] in (",", ";"):
            pieces.pop()
        if pieces:
            pieces[0] = (pieces[0][0], pieces[0][1], "")
        return pieces
