"""Explicit opt-in smoke test for a configured, free OpenAI-compatible endpoint."""
import asyncio,os,getpass,ai
os.environ.setdefault("LLM_BASE_URL","https://api.groq.com/openai/v1")
os.environ.setdefault("LLM_MODEL","llama-3.1-8b-instant")
if not os.getenv("LLM_API_KEY"): os.environ["LLM_API_KEY"]=getpass.getpass("Free provider key: ")
async def main():
    for question,expected in [('Connect me with the signalman in the tower','ellis'),('Who sold the tickets? Let me speak to the clerk','iris')]:
        actual=await ai.label(question)
        if actual!=expected:raise SystemExit('Unexpected routing or provider unavailable: '+actual)
    print('Two synthetic requests routed correctly. No phone call made.')
if __name__=='__main__': asyncio.run(main())
