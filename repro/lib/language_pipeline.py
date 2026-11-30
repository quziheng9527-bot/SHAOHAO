#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Minimal controlled-language -> Z3 -> controlled surface realization loop."""
from __future__ import annotations

import json
import time
from pathlib import Path

import z3
class ParseError(Exception):
    pass

ControlledParser = object  # 仅用于类型注解；核心求解不需要解析器


def relation_expr(z3ctx, predicate, subject, obj):
    Person, Parent, Ancestor, consts = z3ctx
    const = lambda n: consts.setdefault(n, z3.Const(n, Person))
    base = Parent if predicate == "parent" else Ancestor
    return base(const(subject), const(obj))


def numeric_rhs(z3ctx, item):
    """Resolve the numeric right operand.

    Literal-int right operands keep the original behaviour. A `right_var`
    operand is resolved in the SAME Z3 int context as the left operand, so a
    variable-to-variable relation compares two real observed integers rather
    than a literal. Both come only from injected numeric_fact IR.
    """
    if "right_var" in item:
        return z3ctx.setdefault(item["right_var"], z3.Int(item["right_var"]))
    return item["right"]


def numeric_expr(z3ctx, item):
    ints = z3ctx
    a = ints.setdefault(item["left"], z3.Int(item["left"]))
    rhs = numeric_rhs(ints, item)
    if item["op"] == "gt":
        return a > rhs
    if item["op"] == "lt":
        return a < rhs
    if item["op"] == "eq":
        return a == rhs
    if item["op"] == "sum_eq":
        b = ints.setdefault(item["plus"], z3.Int(item["plus"]))
        return a + b == rhs
    if item["op"] == "mul_eq":
        b = ints.setdefault(item["times"], z3.Int(item["times"]))
        return a * b == rhs
    raise ValueError(f"unsupported numeric op: {item['op']}")


class KB:
    def __init__(self):
        self.rules = []
        self.facts = []
        self.numeric_facts = []

    def add_rule(self, rule):
        if rule not in self.rules:
            self.rules.append(rule)

    @staticmethod
    def rel_key(f):
        return (f["predicate"], f["subject"], f["object"], bool(f["negated"]))

    def add_fact(self, fact):
        key = self.rel_key(fact)
        if any(self.rel_key(f) == key for f in self.facts):
            return False
        self.facts.append({
            "predicate": fact["predicate"],
            "subject": fact["subject"],
            "object": fact["object"],
            "negated": bool(fact["negated"]),
            "source": fact.get("source", "assert"),
        })
        return True

    def add_numeric(self, fact):
        key = fact["expr"]
        if any(f["expr"] == key for f in self.numeric_facts):
            return False
        self.numeric_facts.append({
            "op": fact["op"], "left": fact["left"],
            **({"right": fact["right"]} if "right" in fact else {}),
            **({"right_var": fact["right_var"]} if "right_var" in fact else {}),
            "expr": fact["expr"], "source": fact.get("source", "assert"),
            **({"plus": fact["plus"]} if "plus" in fact else {}),
            **({"times": fact["times"]} if "times" in fact else {}),
        })
        return True

    def retract_relation(self, item):
        key = (item["predicate"], item["subject"], item["object"], bool(item["negated"]))
        for i in range(len(self.facts) - 1, -1, -1):
            if self.rel_key(self.facts[i]) == key:
                self.facts.pop(i)
                return True
        return False

    def retract_numeric(self, item):
        for i in range(len(self.numeric_facts) - 1, -1, -1):
            if self.numeric_facts[i]["expr"] == item["expr"]:
                self.numeric_facts.pop(i)
                return True
        return False

    def summary(self):
        return {"rules": list(self.rules), "facts": list(self.facts), "numeric_facts": list(self.numeric_facts)}


def make_relation_context():
    Person = z3.DeclareSort("Person")
    Parent = z3.Function("Parent", Person, Person, z3.BoolSort())
    Ancestor = z3.Function("Ancestor", Person, Person, z3.BoolSort())
    return Person, Parent, Ancestor, {}


def build_solver(kb: KB, numeric_only=False, timeout_ms=None):
    relation_needed = bool(kb.rules or kb.facts) and not numeric_only
    if numeric_only and not kb.rules and not kb.facts:
        s = z3.SolverFor("QF_NIA")
    else:
        s = z3.Solver()
    s.set(random_seed=0)
    if timeout_ms is not None:
        s.set(timeout=int(timeout_ms))

    z3ctx = {}
    if relation_needed:
        z3ctx = make_relation_context()
        Person, Parent, Ancestor, consts = z3ctx
        x, y, z = z3.Consts("x y z", Person)
        if "parent_implies_ancestor" in kb.rules:
            s.add(z3.ForAll([x, y], z3.Implies(Parent(x, y), Ancestor(x, y))))
        if "ancestor_transitive" in kb.rules:
            s.add(z3.ForAll([x, y, z], z3.Implies(
                z3.And(Ancestor(x, y), Ancestor(y, z)), Ancestor(x, z)
            )))
        for f in kb.facts:
            e = relation_expr(z3ctx, f["predicate"], f["subject"], f["object"])
            s.add(z3.Not(e) if f["negated"] else e)

    ints = {}
    for f in kb.numeric_facts:
        s.add(numeric_expr(ints, f))
    return s, {"relation": z3ctx, "ints": ints}


def stats_dict(s):
    st = s.statistics()
    out = {}
    for k in st.keys():
        try:
            v = st.get_key_value(k)
        except Exception:
            v = "unavailable"
        out[str(k)] = str(v)
    return out


def status_name(r):
    if r == z3.sat:
        return "sat"
    if r == z3.unsat:
        return "unsat"
    if r == z3.unknown:
        return "unknown"
    return str(r)


def classify_entailment(s, q):
    base = s.check()
    out = {
        "base_result": status_name(base),
        "query_result": None,
        "not_query_result": None,
        "status": None,
        "model": None,
        "statistics": None,
    }
    if base == z3.unsat:
        out["status"] = "INCONSISTENT"
        out["statistics"] = stats_dict(s)
        return out
    if base == z3.unknown:
        out["status"] = "UNKNOWN"
        out["statistics"] = stats_dict(s)
        return out
    s.push()
    s.add(q)
    qr = s.check()
    out["query_result"] = status_name(qr)
    if qr == z3.sat:
        out["model"] = str(s.model())
    out["statistics"] = stats_dict(s)
    s.pop()
    s.push()
    s.add(z3.Not(q))
    nr = s.check()
    out["not_query_result"] = status_name(nr)
    s.pop()
    if qr == z3.unsat and nr == z3.sat:
        out["status"] = "REFUTED"
    elif qr == z3.sat and nr == z3.unsat:
        out["status"] = "ENTAILED"
    elif qr == z3.sat and nr == z3.sat:
        out["status"] = "UNDERDETERMINED"
    elif qr == z3.unknown or nr == z3.unknown:
        out["status"] = "UNKNOWN"
    else:
        out["status"] = "INCONSISTENT_OR_OTHER"
    return out


def solve_query(kb: KB, query: dict) -> dict:
    if query["query_kind"] == "relation":
        s, ctx = build_solver(kb)
        Person, Parent, Ancestor, consts = ctx["relation"]
        q = relation_expr(ctx["relation"], query["predicate"], query["subject"], query["object"])
        if query["negated"]:
            q = z3.Not(q)
        out = classify_entailment(s, q)
        out["query_expr"] = str(q)
        out["solver_kind"] = "Solver (relations + arithmetic)"
        return out

    if query["query_kind"] == "numeric":
        # Pure numeric queries use QF_NIA with a 1 ms timeout for the unknown path.
        timeout = 1 if query["op"] == "mul_eq" else None
        s, ctx = build_solver(kb, numeric_only=True, timeout_ms=timeout)
        q = numeric_expr(ctx["ints"], query)
        out = classify_entailment(s, q)
        out["query_expr"] = str(q)
        out["solver_kind"] = "SolverFor(QF_NIA) with 1 ms timeout" if timeout else "SolverFor(QF_NIA)"
        out["timeout_ms"] = timeout
        return out

    if query["query_kind"] == "value":
        s, ctx = build_solver(kb, numeric_only=True)
        base = s.check()
        out = {"base_result": status_name(base), "status": None, "value": None, "unique": None,
               "model": None, "statistics": stats_dict(s), "solver_kind": "SolverFor(QF_NIA)"}
        if base == z3.unsat:
            out["status"] = "INCONSISTENT"
            return out
        if base == z3.unknown:
            out["status"] = "UNKNOWN"
            return out
        name = query["name"]
        var = ctx["ints"].setdefault(name, z3.Int(name))
        m = s.model()
        v = m.eval(var, model_completion=True)
        out["value"] = str(v)
        out["model"] = str(m)
        s.push()
        s.add(var != v)
        other = s.check()
        s.pop()
        if other == z3.unsat:
            out["unique"] = True
            out["status"] = "VALUE_UNIQUE"
        elif other == z3.sat:
            out["unique"] = False
            out["status"] = "VALUE_WITNESS"
        else:
            out["unique"] = None
            out["status"] = "UNKNOWN"
        return out

    raise ValueError(f"unknown query_kind: {query['query_kind']}")


def _zh_units(query: dict, units: dict | None) -> str:
    """Attach the real observation units used by this query to the Chinese text."""
    if not units:
        return ""
    names = []
    for key in ("name", "left", "right_var", "plus", "times"):
        var = query.get(key)
        if var and var in units and var not in names:
            names.append(var)
    if not names:
        return ""
    return "（量纲：" + "，".join(f"{n}={units[n]}" for n in names) + "）"


def _render_zh(query: dict, result: dict, parse_error: str | None, units: dict | None) -> str:
    """Chinese realization of the SAME query/result IR; no second inference path."""
    if parse_error is not None:
        return "该句不在受控语言范围内，无法解析；未断言任何事实或结论。"
    status = result["status"]
    units = _zh_units(query, units)
    if query["query_kind"] == "numeric":
        expr = query["expr"]
        if status == "ENTAILED":
            return f"是。根据当前事实，{expr} 必然为真。{units}".rstrip()
        if status == "REFUTED":
            return f"否。根据当前事实，{expr} 必然为假。{units}".rstrip()
        if status == "UNDERDETERMINED":
            return f"当前事实不能确定 {expr} 是否成立。{units}".rstrip()
        if status == "INCONSISTENT":
            return f"当前事实不一致，未对 {expr} 断言任何结论。{units}".rstrip()
        if status == "UNKNOWN":
            return f"Z3 返回 unknown，未对 {expr} 断言任何结论。{units}".rstrip()
        return f"未对 {expr} 产生受支持的结论。{units}".rstrip()
    if query["query_kind"] == "value":
        name = query["name"]
        if status in ("VALUE_UNIQUE", "VALUE_WITNESS"):
            tail = "唯一取值" if status == "VALUE_UNIQUE" else "并非唯一"
            return f"{name} = {result['value']} 是与当前事实一致的{tail}。{units}".rstrip()
        if status == "INCONSISTENT":
            return f"当前事实不一致，未断言 {name} 的取值。{units}".rstrip()
        if status == "UNKNOWN":
            return f"Z3 返回 unknown，未断言 {name} 的取值。{units}".rstrip()
        return f"未对 {name} 产生受支持的取值结论。{units}".rstrip()
    if query["query_kind"] == "relation":
        rel = query["predicate"]
        target = f"{query['subject']} 与 {query['object']} 的 {rel} 关系"
        if status == "ENTAILED":
            return f"是。当前事实必然支持：{target}。"
        if status == "REFUTED":
            return f"否。当前事实必然否定：{target}。"
        if status == "UNDERDETERMINED":
            return f"当前事实不能确定：{target}。"
        if status == "INCONSISTENT":
            return "当前事实不一致；未断言任何关系结论。"
        if status == "UNKNOWN":
            return "Z3 返回 unknown；未断言任何关系结论。"
    return "不支持的查询。"


def render(query: dict, result: dict, parse_error: str | None = None,
           lang: str = "en", units: dict | None = None) -> str:
    if lang == "zh":
        return _render_zh(query, result, parse_error, units)
    if parse_error is not None:
        return ("I cannot parse this sentence within the supported controlled language; "
                "no fact or conclusion is asserted.")
    status = result["status"]
    if query["query_kind"] == "relation":
        rel = query["predicate"]
        article = "an" if rel == "ancestor" else "a"
        target = f"{query['subject']} is {'not ' if query['negated'] else ''}{article} {rel} of {query['object']}"
        if status == "ENTAILED":
            return f"Yes. It is necessarily true that {target}."
        if status == "REFUTED":
            return f"No. It is necessarily false that {target}."
        if status == "UNDERDETERMINED":
            return f"The current facts do not determine whether it is true that {target}."
        if status == "INCONSISTENT":
            return f"The current facts are inconsistent; no conclusion about whether {target} is asserted."
        if status == "UNKNOWN":
            return f"Z3 returned unknown; no conclusion about whether {target} is asserted."
        return f"No supported conclusion was produced for: {target}."

    if query["query_kind"] == "numeric":
        expr = query["expr"]
        if status == "ENTAILED":
            return f"Yes. It is necessarily true that {expr}."
        if status == "REFUTED":
            return f"No. It is necessarily false that {expr}."
        if status == "UNDERDETERMINED":
            return f"The current facts do not determine whether {expr} is true."
        if status == "INCONSISTENT":
            return f"The current facts are inconsistent; no conclusion about {expr} is asserted."
        if status == "UNKNOWN":
            return f"Z3 returned unknown; no conclusion about {expr} is asserted."
        return f"No supported conclusion was produced for: {expr}."

    if query["query_kind"] == "value":
        name = query["name"]
        if status == "VALUE_UNIQUE":
            return f"{name} = {result['value']} is the only value consistent with the current facts."
        if status == "VALUE_WITNESS":
            return f"One satisfying assignment gives {name} = {result['value']}; the value is not unique."
        if status == "INCONSISTENT":
            return f"The current facts are inconsistent; no value for {name} is asserted."
        if status == "UNKNOWN":
            return f"Z3 returned unknown; no value for {name} is asserted."
        return f"No supported value conclusion was produced for {name}."

    return "Unsupported query."


def validate_generation(text: str, status: str, query: dict, result: dict,
                        lang: str = "en") -> tuple[bool, str]:
    checks = {
        "ENTAILED": "necessarily true",
        "REFUTED": "necessarily false",
        "UNDERDETERMINED": "do not determine",
        "INCONSISTENT": "inconsistent",
        "UNKNOWN": "unknown",
        "VALUE_UNIQUE": "only value",
        "VALUE_WITNESS": "not unique",
        "PARSE_ERROR": "cannot parse",
    }
    checks_zh = {
        "ENTAILED": "必然为真",
        "REFUTED": "必然为假",
        "UNDERDETERMINED": "不能确定",
        "INCONSISTENT": "不一致",
        "UNKNOWN": "unknown",
        "VALUE_UNIQUE": "唯一取值",
        "VALUE_WITNESS": "并非唯一",
        "PARSE_ERROR": "无法解析",
    }
    checks = checks_zh if lang == "zh" else checks
    marker = checks.get(status)
    if marker is None:
        return False, f"no marker for status {status}"
    if marker.lower() not in text.lower():
        return False, f"missing status marker {marker!r}"
    if status == "PARSE_ERROR":
        no_fact = "未断言任何事实或结论" if lang == "zh" else "no fact or conclusion"
        return (no_fact in text, "parse-failure text must not assert facts")
    if query["query_kind"] == "relation":
        if query["subject"] not in text or query["object"] not in text:
            return False, "subject/object missing from realization"
    elif query["query_kind"] == "numeric":
        if query["expr"] not in text:
            return False, "numeric expression missing from realization"
    elif query["query_kind"] == "value":
        if query["name"] not in text:
            return False, "value variable missing from realization"
        if status in ("VALUE_UNIQUE", "VALUE_WITNESS") and str(result.get("value")) not in text:
            return False, "computed value missing from realization"
    return True, "ok"


def normalize_ir(ir: dict | None) -> dict | None:
    if ir is None:
        return None
    keys = ("kind", "predicate", "subject", "object", "negated", "source", "rule",
            "query_kind", "name", "op", "left", "plus", "times", "right", "right_var",
            "expr", "target_kind")
    return {k: ir[k] for k in keys if k in ir}


def run_cases(cases_path: str, parser: ControlledParser):
    cases = json.loads(Path(cases_path).read_text(encoding="utf-8"))
    kb = KB()
    records = []
    parse_total = parse_ok = reasoning_total = reasoning_ok = nlg_total = nlg_ok = 0
    unsupported_total = unsupported_ok = 0
    t0 = time.perf_counter()
    import z3 as _z3  # local alias not used, documents the solver dependency in this module

    for scenario in cases["scenarios"]:
        for i, step in enumerate(scenario["steps"], 1):
            sentence = step["sentence"]
            expected_parse = normalize_ir(step.get("parse"))
            expected_status = step.get("status")
            parse_error = None
            parsed = None
            t_parse = time.perf_counter_ns()
            try:
                parsed = parser.parse(sentence)
            except ParseError as exc:
                parse_error = str(exc)
            parse_ms = (time.perf_counter_ns() - t_parse) / 1_000_000
            rec = {
                "scenario": scenario["id"],
                "step": i,
                "sentence": sentence,
                "expected_parse": expected_parse,
                "expected_status": expected_status,
                "parse_error": parse_error,
                "parse_ms": parse_ms,
                "parse_ok": None,
                "ir": normalize_ir(parsed.ir) if parsed else None,
                "action": None,
                "solve": None,
                "solve_ms": None,
                "nlg_ms": None,
                "nlg": None,
                "nlg_ok": None,
                "status": None,
            }
            if expected_parse is None:
                unsupported_total += 1
                rec["parse_ok"] = parse_error is not None
                if rec["parse_ok"]:
                    unsupported_ok += 1
                    rec["status"] = "PARSE_ERROR"
                    t_nlg = time.perf_counter_ns()
                    rec["nlg"] = render(None, {}, parse_error=parse_error)
                    rec["nlg_ms"] = (time.perf_counter_ns() - t_nlg) / 1_000_000
                    ok, why = validate_generation(rec["nlg"], "PARSE_ERROR", None, {})
                    rec["nlg_ok"] = ok
                    rec["nlg_check"] = why
                    nlg_total += 1
                    nlg_ok += int(ok)
                records.append(rec)
                continue

            parse_total += 1
            rec["parse_ok"] = (normalize_ir(parsed.ir) == expected_parse) if parsed else False
            parse_ok += int(rec["parse_ok"])
            if parsed is None:
                records.append(rec)
                continue

            ir = parsed.ir
            kind = ir["kind"]
            if kind in ("rule", "fact", "numeric_fact"):
                if kind == "rule":
                    kb.add_rule(ir["rule"])
                    rec["action"] = "added_rule"
                elif kind == "fact":
                    kb.add_fact(ir)
                    rec["action"] = "added_fact"
                else:
                    kb.add_numeric(ir)
                    rec["action"] = "added_numeric_fact"
                rec["status"] = "ASSERTED"
            elif kind == "retract":
                if ir.get("target_kind") == "relation":
                    ok = kb.retract_relation(ir)
                else:
                    ok = kb.retract_numeric(ir)
                rec["action"] = "retracted" if ok else "retract_failed"
                rec["status"] = "RETRACTED" if ok else "RETRACT_FAILED"
            elif kind == "query":
                t_solve = time.perf_counter_ns()
                solve = solve_query(kb, ir)
                rec["solve_ms"] = (time.perf_counter_ns() - t_solve) / 1_000_000
                rec["solve"] = solve
                rec["status"] = solve["status"]
                reasoning_total += 1
                rec["reasoning_ok"] = (solve["status"] == expected_status)
                reasoning_ok += int(rec["reasoning_ok"])
                t_nlg = time.perf_counter_ns()
                rec["nlg"] = render(ir, solve)
                rec["nlg_ms"] = (time.perf_counter_ns() - t_nlg) / 1_000_000
                ok, why = validate_generation(rec["nlg"], solve["status"], ir, solve)
                rec["nlg_ok"] = ok
                rec["nlg_check"] = why
                nlg_total += 1
                nlg_ok += int(ok)
            else:
                rec["status"] = "UNSUPPORTED_IR"
            records.append(rec)

    elapsed = time.perf_counter() - t0
    return {
        "records": records,
        "metrics": {
            "parse_total": parse_total,
            "parse_correct": parse_ok,
            "parse_accuracy": parse_ok / parse_total if parse_total else None,
            "unsupported_total": unsupported_total,
            "unsupported_detected": unsupported_ok,
            "unsupported_accuracy": unsupported_ok / unsupported_total if unsupported_total else None,
            "reasoning_total": reasoning_total,
            "reasoning_correct": reasoning_ok,
            "reasoning_accuracy": reasoning_ok / reasoning_total if reasoning_total else None,
            "nlg_total": nlg_total,
            "nlg_correct": nlg_ok,
            "nlg_accuracy": nlg_ok / nlg_total if nlg_total else None,
            "wall_sec": elapsed,
        },
        "kb_final": kb.summary(),
        "parser_load_ms": parser.load_ms,
        "parser_model": parser.nlp.meta.get("name"),
        "parser_model_version": parser.nlp.meta.get("version"),
    }
