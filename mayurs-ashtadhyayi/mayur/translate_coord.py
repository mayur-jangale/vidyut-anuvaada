"""Coordination for the template renderer (a mixin of ``translate_core._Renderer``).

च stands after the first word of the phrase it joins. When the word it follows has a partner before it
(the same role under the same head: शराणां धनुषश्च "of arrows and of bow"), "and" goes before that word's
phrase. When the word has no partner, the particle joins the larger phrase or the clause the word belongs
to (विहगाश्च ... प्रानृत्यन् "and the birds ... danced"; सुग्रीवः शङ्कितश्चासीत् "and Sugrīva was suspected"),
so its "and" moves up to that phrase or to the front of the clause. On the first of two partners that both
carry च (X च Y च, "both X and Y") the first one is left unsaid."""

from __future__ import annotations

from typing import Optional

Piece = tuple[str, Optional[int], str]
_NOMINAL = frozenset({"कर्ता", "कर्म", "करण", "सम्प्रदान", "अपादान", "अधिकरण", "विधेय", "सम्बन्ध"})
_PASS_THROUGH = frozenset({"पूर्वकालक्रिया", "अव्यय"})
_JOINERS = frozenset({"and", "or"})


class CoordinationMixin:
    def is_and(self, k: int) -> bool:
        return self.role(k) == "अव्यय" and self.text(k) == "and"

    def partners(self, h: int) -> tuple[list[int], list[int]]:
        """Words before and after ``h`` with its role under the same head (its coordinands)."""
        w = self.words[h]
        if w.head is None or not 0 <= w.head < len(self.words):
            return [], []
        head = self.resolve(w.head)
        same = [k for k in self.children.get(head, []) if k != h and self.role(k) == self.role(h)
                and not self.words[k].in_compound and self.case(k) == self.case(h)]
        first = [head] if self.role(head) == self.role(h) and self.case(head) == self.case(h) else []  # Y hung on X
        return first + [k for k in same if self.pos[k] < self.pos[h]], [k for k in same if self.pos[k] > self.pos[h]]

    def case(self, k: int) -> Optional[str]:
        m = self.words[k].morph
        return m.vibhakti if m is not None else None

    def climbs(self, h: int) -> bool:
        """True when a च on ``h`` belongs to the phrase above it: ``h`` is a nominal, or a qualifier that is not
        a name (a name hung on a name is its partner: "Rāma and Lakṣmaṇa"), with no partner before it; or an
        absolutive or particle."""
        r = self.role(h)
        m = self.words[h].morph
        qualifier = r == "विशेषण" and m is not None and m.kind == "subanta" and not self.words[h].gloss[:1].isupper()
        if r in _PASS_THROUGH:
            return True
        return (r in _NOMINAL or qualifier) and not self.partners(h)[0]

    def scope_conjunctions(self) -> None:
        """Re-hang each "and" (च) on the phrase it joins; see the module note."""
        n = len(self.words)
        for c in [k for k in self.order if self.is_and(k) and not self.words[k].in_compound]:
            w = self.words[c]
            if w.head is None or not 0 <= w.head < n:
                continue
            host = self.resolve(w.head)
            before, after = self.partners(host)
            after += [k for k in self.children.get(host, []) if host in self.partners(k)[0]]  # Y hung on X
            if not before and after and any(self.is_and(x) for k in after for x in self.children.get(k, [])):
                rest = self.children.get(c, [])  # (an एव on the च stays with the phrase)
                self.children[host] = sorted([k for k in self.children.get(host, []) if k != c] + rest,
                                             key=lambda k: self.pos[k])
                self.used.add(c)  # the first च of "X च Y च": one "and" is enough
                continue
            top, seen = host, {host}
            while self.climbs(top) and self.words[top].head is not None and 0 <= self.words[top].head < n:
                up = self.resolve(self.words[top].head)
                if up in seen:
                    break  # a cycle of heads: stay where it is
                seen.add(up)
                top = up
            if top != host:
                self.children[host] = [k for k in self.children.get(host, []) if k != c]
                self.children.setdefault(top, []).append(c)
                self.children[top].sort(key=lambda k: self.pos[k])

    def listed(self, parts: list[list[Piece]]) -> list[Piece]:
        """Three or more phrases of which only the last opens with "and" (X Y Z च): "X, Y and Z"."""
        parts = [p for p in parts if p]
        joined = [p for p in parts if p[0][0] in _JOINERS and p[0][1] is not None]
        if len(parts) < 3 or joined != parts[-1:]:
            return [x for p in parts for x in p]
        out: list[Piece] = []
        for n, p in enumerate(parts):
            out += ([(",", None, "")] if 0 < n < len(parts) - 1 else []) + p
        return out

    def gapped(self, subj: list[int]) -> list[Piece]:
        """Subjects after the first that each have a predicate of their own share the verb of the first:
        ब्राह्मणः नित्योदकः स्यात् नित्यशस्त्रश्च क्षत्रियः "brahmin should be eternal-water, and kṣatriya
        eternal-weapon". Their phrases (rendered here, after a comma) close the clause; [] when not so."""
        def preds(k: int) -> list[int]:
            return [c for c in self.children.get(k, []) if self.role(c) == "विधेय" and c not in self.used]
        if len(subj) < 2 or not all(preds(k) for k in subj):
            return []
        out: list[Piece] = []
        for k in subj[1:]:
            mine = preds(k)
            out += [(",", None, "")] + self.np(k, [c for c in self.children.get(k, []) if c not in mine])
            out += [x for c in mine for x in self.np(c)]
        return out

    def shares_subject(self, prev: int, v: int) -> bool:
        """True when finite verb ``v`` takes the subject of ``prev``, the verb before it, and च joins them:
        प्रानृत्यन् व्यनदंश्च "danced and roared". Both are active main verbs of one person and number, and ``v``
        has no subject, absolutive, vocative or quotation of its own."""
        pm, vm = self.words[prev].morph, self.words[v].morph
        if pm is None or vm is None or pm.kind != "tinanta" or vm.kind != "tinanta" or vm.lakara == "लोट्":
            return False
        if (pm.prayoga or "कर्तरि") != "कर्तरि" or (vm.prayoga or "कर्तरि") != "कर्तरि":
            return False
        if (pm.purusha, pm.vacana) != (vm.purusha, vm.vacana):
            return False
        n = len(self.words)
        if any(self.words[x].head is not None and 0 <= self.words[x].head < n for x in (prev, v)):
            return False
        kids = self.children.get(v, [])
        if any(self.role(k) in ("कर्ता", "पूर्वकालक्रिया", "सम्बोधन") for k in kids):
            return False
        if self.quote_of(v) is not None or self.quote_of(prev) is not None:
            return False
        return any(self.is_and(k) for k in kids)
