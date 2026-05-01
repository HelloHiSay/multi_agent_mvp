import asyncio
import random
import time

class FakeLLM:
    async def generate(self, prompt: str) -> str:
        await asyncio.sleep(0.3)
        return f"[LLM] {prompt[:50]}..."

llm = FakeLLM()

class PlannerAgent:
    async def act(self, task, context):
        steps = [{"step": i, "action": f"action_{i}"} for i in range(1, random.randint(2,4))]
        return {"plan": steps}

class ExecutorAgent:
    async def act(self, task, context):
        return {"result": await llm.generate(str(task))}

class ReviewerAgent:
    async def act(self, task, context):
        return {"approved": random.random() > 0.2}

class MemoryAgent:
    async def act(self, task, context):
        context.setdefault("history", []).append(task)

class Coordinator:
    def __init__(self):
        self.planner = PlannerAgent()
        self.executor = ExecutorAgent()
        self.reviewer = ReviewerAgent()
        self.memory = MemoryAgent()

    async def run_task(self, task, context):
        print("Planning...")
        plan = await self.planner.act(task, context)

        results = []
        for step in plan["plan"]:
            print("Executing:", step)
            result = await self.executor.act(step, context)

            review = await self.reviewer.act(result, context)
            if not review["approved"]:
                print("Retrying...")
                result = await self.executor.act(step, context)

            await self.memory.act(result, context)
            results.append(result)

        return results

async def main():
    context = {}
    coordinator = Coordinator()

    tasks = [
        {"type": "marketing", "goal": "写5条小红书文案"},
        {"type": "analysis", "goal": "分析用户增长"}
    ]

    for task in tasks:
        print("\nNew Task:", task)
        result = await coordinator.run_task(task, context)
        print("Result:", result)

if __name__ == "__main__":
    asyncio.run(main())
