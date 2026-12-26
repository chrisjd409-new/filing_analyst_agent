import ast
import operator

from ask import apple_10k, claude

MAX_STEPS = 8

SYSTEM = """You are a financial analyst answering questions about Apple's 10-K filing.
Use search_filings to find facts. If the results don't contain the answer, search again with different words.
Use calculate for any math. Never do math in your head.
Use only facts from the search results, never outside knowledge.
Cite each fact with its chunk ID in double brackets, for example [[apple_10k_205]].
Write dollar amounts in millions with commas, the way the filing does, for example $123,456 million.
If the filing doesn't contain the answer after a few searches, reply "not found"."""

# what Claude reads to decide which tool to use
TOOLS = [
    {
        "name": "search_filings",
        "description": "Search Apple's 10-K and return the 5 closest chunks of text with their IDs.",
        "input_schema": {
            "type": "object",
            "properties": {"query": {"type": "string", "description": "What to look for"}},
            "required": ["query"],
        },
    },
    {
        "name": "calculate",
        "description": "Do arithmetic with + - * / and parentheses. No commas inside numbers.",
        "input_schema": {
            "type": "object",
            "properties": {"expression": {"type": "string", "description": "For example: (120 - 100) / 100"}},
            "required": ["expression"],
        },
    },
]


def search_filings(query):
    results = apple_10k.query(query_texts=query, n_results=5)
    pairs = zip(results["ids"][0], results["documents"][0])
    return "\n\n".join(f"[{chunk_id}]\n{doc}" for chunk_id, doc in pairs)


OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.USub: operator.neg,
}


def calculate(expression):
    # safer than eval(), which would run any code it is given
    def solve(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](solve(node.left), solve(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](solve(node.operand))
        raise ValueError("only numbers and + - * / are allowed")

    return str(solve(ast.parse(expression, mode="eval").body))


FUNCTIONS = {"search_filings": search_filings, "calculate": calculate}


def run_agent(question):
    messages = [{"role": "user", "content": question}]
    steps = []

    for _ in range(MAX_STEPS):
        response = claude.messages.create(
            model="claude-haiku-5-5",
            max_tokens=2000,
            system=SYSTEM,
            tools=TOOLS,
            messages=messages,
        )

        # no tool requested: this is the final answer
        if response.stop_reason != "tool_use":
            answer = "".join(b.text for b in response.content if b.type == "text")
            return answer, steps

        # otherwise run each tool and send the results back
        messages.append({"role": "assistant", "content": response.content})
        tool_results = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            result = {"type": "tool_result", "tool_use_id": block.id}
            try:
                result["content"] = FUNCTIONS[block.name](**block.input)
            except Exception as error:
                result["content"] = f"Error: {error}"
                result["is_error"] = True
            tool_results.append(result)
            steps.append({"tool": block.name, "input": block.input, "result": result["content"]})
        messages.append({"role": "user", "content": tool_results})

    return "Stopped: too many steps without an answer.", steps


if __name__ == "__main__":
    answer, steps = run_agent("By how many million dollars did Apple's total net sales grow from 2025 to 2026?")
    for step in steps:
        print(step["tool"], step["input"])
    print(answer)