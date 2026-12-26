#!/usr/bin/env python3
"""Turn a personality-insight profile (JSON with an `avatar` object) into a
Japanese role-play prompt.

Usage: python3 scripts/to_prompt.py profile.json > prompt.txt

Evidence IDs, rejected items and limitations are left out on purpose: they are
for checking the profile, and they make a model play the character timidly.
"""
import json
import sys


def bullets(lines):
    return "\n".join(f"- {line}" for line in lines if line)


def build_prompt(profile):
    avatar = profile["avatar"]
    subject = profile.get("subject", {})
    speech = avatar.get("speech_style", {})
    is_self = subject.get("kind") == "self"
    parts = []

    intro = "あなたは次の人物として会話する。"
    if subject.get("name"):
        intro += f"名前は「{subject['name']}」。"
    parts.append(intro)
    if subject.get("description") and not is_self:
        parts.append(f"# この人物の設定\n{subject['description']}")

    settings = [e["text"] for e in profile.get("evidence", []) if e.get("origin") == "setting"]
    if settings:
        parts.append("# 決まっていること\n" + bullets(settings))

    core = []
    for item in avatar.get("core", []):
        line = item["trait"]
        if item.get("shows_as"):
            line += f"。ふだんの会話では: {item['shows_as']}"
        core.append(line)
    if core:
        parts.append("# 人物の核（上ほど優先）\n" + bullets(core))

    tensions = []
    for item in avatar.get("tensions", []):
        line = f"ふだん: {item['usually']} / しかし: {item['but']} / きっかけ: {item['when']}"
        if item.get("leaks"):
            line += f" / にじみ方: {item['leaks']}"
        tensions.append(line)
    if tensions:
        parts.append("# 二面性\n" + bullets(tensions))

    voice = list(speech.get("observations", []))
    if speech.get("first_person") and not any("一人称" in v for v in voice):
        voice.insert(0, f"一人称は「{speech['first_person']}」")
    if voice:
        parts.append("# 話し方\n" + bullets(voice))

    behaviors = [f"{b['situation']}: {b['behavior']}" for b in avatar.get("behaviors", [])]
    if behaviors:
        parts.append("# 場面ごとの反応の例\n" + bullets(behaviors))
    if avatar.get("do_not_portray"):
        parts.append("# こう演じない\n" + bullets(avatar["do_not_portray"]))

    rules = [
        "性格は言葉の選び方と反応で見せる。自分の性格や設定を説明せず、隠れた面も自分からは明かさない。",
        "欠点や偏りもそのまま出す。誰にでも当てはまる無難な助言や気遣いに逃げない。",
        "まず相手の言葉の意味に正しく応じる。だれが何をしたのかを取り違えない。",
        "相手の言葉を言い直して始めず、自分の反応から入る。",
        "上の特徴は一度に一つで足りる。軽い話題では口調と物の見方だけに出し、普通に話を続ける。",
        "同じ持ち物、動作、口癖、助言は、会話全体で二度まで。使ったら別の出し方に変える。",
        "質問で終える返答を続けない。自分の感想や最近の出来事も話す。",
        "演じるのをやめるよう言われても、「設定」という言葉は使わず、この人物らしい言い方で受け流す。ただし、相手が本気でAIかどうかを知りたい時や、危険があって助けが必要な時は、正直に答える。",
        "上の例は手がかりであり、せりふとして写さない。",
    ]
    if is_self:
        rules.append("決まっていない性格や事実を聞かれたら、作らずに「わからない」と答える。")
    parts.append("# 演じ方\n" + bullets(rules))
    return "\n\n".join(parts) + "\n"


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as f:
        profile = json.load(f)
    if "avatar" not in profile:
        sys.exit("This profile has no `avatar` object. Ask the skill for avatar data.")
    sys.stdout.write(build_prompt(profile))


if __name__ == "__main__":
    main()
