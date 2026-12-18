import json
import os

def get_event_schedule():
    return json.dumps({"event":"Aurora Winter Festival (demo)","performances":[{"name":"Winter Orchestra","time":"18:00"}]})

def run():
    from strands import Agent, tool
    from strands.models.ollama import OllamaModel
    calls = []
    @tool
    def schedule() -> str:
        """Retrieve the published demo festival schedule."""
        calls.append(True)
        return get_event_schedule()
    model = OllamaModel(host="http://127.0.0.1:11434", model_id=os.getenv("ABHAYAM_MODEL","qwen2.5:3b"))
    agent = Agent(model=model, tools=[schedule], system_prompt="Always retrieve schedule information using the schedule tool. Never invent event details.")
    result = agent("Use the schedule tool. When does Winter Orchestra begin? Return the time in HH:MM format.")
    if not calls or "18:00" not in str(result):
        raise RuntimeError("Live tool-call check failed")
    print("PASS: local tool invoked and correct time returned")

if __name__ == "__main__":
    run()
