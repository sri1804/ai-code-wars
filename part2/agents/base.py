"""Shared code: ask for JSON, check it, and give the model one chance to correct a bad reply."""
import json


class _Invalid:
    """The model's reply was unusable twice. Not the same as 'I found nothing' (None)."""
    def __bool__(self):
        return False


INVALID = _Invalid()


class Agent:
    team = ""

    def __init__(self, llm, log):
        self.llm, self.log = llm, log

    def ask(self, system, prompt, seed, task, meta, schema=None):
        reply = self.llm.chat(system, prompt, seed, schema, {**meta, "task": task})
        self.log("llm_call", team=self.team, task=task, seed=seed, prompt=prompt, reply=reply.text,
                 prompt_tokens=reply.prompt_tokens, output_tokens=reply.output_tokens, seconds=reply.seconds)
        return reply.text

    def ask_json(self, system, prompt, seed, task, meta, schema, parse):
        error = ""
        for i in range(2):
            text = self.ask(system, prompt + error, seed + i, task, meta, schema)
            try:
                return parse(json.loads(text))
            except ValueError as e:  # covers bad JSON and ReportError
                self.log("invalid_reply", team=self.team, task=task, error=str(e))
                error = f"\n\nYour last reply could not be used: {e}\nReply again with valid JSON."
        return INVALID
