import sys

from eval.questions import questions

# "rag" tests ask.py, "agent" tests agent.py
mode = sys.argv[1] if len(sys.argv) > 1 else "rag"

if mode == "agent":
    from agent import run_agent
else:
    from ask import ask

score = 0

for q in questions:
    if mode == "agent":
        answer, steps = run_agent(q["question"])
    else:
        answer = ask(q["question"]) or ""   # "" if Claude returned no text

    passed = q["expected"].lower() in answer.lower()

    if passed:
        score += 1

    print("PASS" if passed else "FAIL", "-", q["question"])
    if not passed:
        print("   expected:", q["expected"])
        print("   got:", answer)

print(f"\n{mode} score: {score}/{len(questions)}")