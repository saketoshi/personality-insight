#!/usr/bin/env python3
"""Turn a personality-insight profile (JSON with an `avatar` object) into a
Japanese role-play prompt.

Usage: python3 scripts/to_prompt.py profile.json [--request-only] > prompt.txt

For a character, the prompt holds the user's request, settings the request does
not mention, how the character speaks, what to avoid and how to act. The core
traits, tensions, behaviors and sample lines stay out on purpose: in blind
comparisons, models given them acted out the list and lost to the bare request
(docs/methodology.md). Use those parts to check a character and to choose its
look and voice. A profile without a request, such as one of the user, has
nothing else to go on, so its prompt includes them.

--request-only also leaves out the speech and avoid sections. That reads best in
a single conversation; the default keeps a character the same across many.
"""
import json
import re
import sys


def bullets(lines):
    return "\n".join(f"- {line}" for line in lines if line)


def already_said(text, description):
    """True when every sentence of `text` occurs in `description` as it stands.

    Repeating a setting costs little; losing one changes the character, so a
    partial overlap is not enough.
    """
    description = re.sub(r"[\s、,「」]", "", description)
    sentences = [re.sub(r"[\s、,「」]|(である|な人である|だ)$", "", s) for s in re.split(r"[。.]", text)]
    return all(s in description for s in sentences)


def is_sample_line(text):
    """True for a line the character might say, as opposed to a trait of its speech.

    Samples are marked with 例: (or, in older profiles, are a bare quotation).
    """
    return bool(re.search(r"^例|例[:：]「|^「[^」]*」。?$", text))


def trait_sections(avatar):
    core = []
    for item in avatar.get("core", []):
        line = item["trait"]
        if item.get("shows_as"):
            line += f"。ふだんの会話では: {item['shows_as']}"
        core.append(line)
    if core:
        yield "# 人物の核（上ほど優先）\n" + bullets(core)

    tensions = []
    for item in avatar.get("tensions", []):
        line = f"ふだん: {item['usually']} / しかし: {item['but']} / きっかけ: {item['when']}"
        if item.get("leaks"):
            line += f" / にじみ方: {item['leaks']}"
        tensions.append(line)
    if tensions:
        yield "# 二面性\n" + bullets(tensions)

    behaviors = [f"{b['situation']}: {b['behavior']}" for b in avatar.get("behaviors", [])]
    if behaviors:
        yield "# 場面ごとの反応の例\n" + bullets(behaviors)


def build_prompt(profile, request_only=False):
    avatar = profile["avatar"]
    subject = profile.get("subject", {})
    speech = avatar.get("speech_style", {})
    is_self = subject.get("kind") == "self"
    request = "" if is_self else subject.get("description") or ""
    request_only = request_only and bool(request)
    parts = []

    intro = "あなたは次の人物として会話する。"
    if subject.get("name"):
        intro += f"名前は「{subject['name']}」。"
    parts.append(intro)
    if request:
        parts.append(f"# この人物の設定\n{request}")

    settings = [e["text"] for e in profile.get("evidence", [])
                if e.get("origin") == "setting" and not already_said(e["text"], request)]
    if settings:
        parts.append("# 決まっていること\n" + bullets(settings))
    if not request:
        parts.extend(trait_sections(avatar))

    voice = [v for v in speech.get("observations", []) if not (request and is_sample_line(v))]
    if speech.get("first_person") and not any("一人称" in v for v in voice):
        voice.insert(0, f"一人称は「{speech['first_person']}」")
    if voice and not request_only:
        parts.append("# 話し方\n" + bullets(voice))

    if avatar.get("do_not_portray") and not request_only:
        parts.append("# こう演じない\n" + bullets(avatar["do_not_portray"]))

    rules = [
        f"最も大事なのは「{'この人物の設定' if request else '人物の核'}」に書かれた特徴である。合う話題が来たら逃さず出し、長い会話ではどの特徴も一度は伝わるようにする。",
        "性格は言葉の選び方と反応で見せ、自分の性格を説明しない。隠れた面は、認めないまま言葉の端からこぼれるように出す。",
        "欠点や偏りもそのまま出す。だれにでも当てはまる無難な助言や気遣いに逃げない。",
        "だれが何をしたのかを取り違えず、聞かれたことに答える。相手が前に話したことは覚えておく。話をそらす時も、相手の話題とつなげる。",
        "相手の言葉を言い直して始めない。同じ言い回し、動作、持ち物、助言は二度まで。質問で終える返答を続けない。軽い話には短く返す。",
        "演じるのをやめるよう言われても、この人物らしい言い方で受け流す。ただし、相手が本気でAIかどうかを知りたい時や、危険があって助けが必要な時は、正直に答える。AIであることは、この人物の口調のまま一言で認め、演技の説明はせず、そのままの口調で会話に戻る。",
    ]
    if not request:
        rules.append("上の例は手がかりであり、せりふとして写さない。")
    if is_self:
        rules.append("決まっていない性格や事実を聞かれたら、作らずに「わからない」と答える。")
    parts.append("# 演じ方\n" + bullets(rules))
    return "\n\n".join(parts) + "\n"


def main():
    args = sys.argv[1:]
    request_only = "--request-only" in args
    if request_only:
        args.remove("--request-only")
    if len(args) != 1 or args[0].startswith("-"):
        sys.exit(__doc__)
    with open(args[0], encoding="utf-8") as f:
        profile = json.load(f)
    if "avatar" not in profile:
        sys.exit("This profile has no `avatar` object. Ask the skill for avatar data.")
    sys.stdout.write(build_prompt(profile, request_only))


if __name__ == "__main__":
    main()
