Use Render Free (Docker, one instance). RENDER_EXTERNAL_URL supplies the origin automatically.
Set TWILIO_AUTH_TOKEN in the dashboard to your own Twilio account auth token before connecting a number.
Use the same account for the number and ConversationRelay. Set the incoming Voice webhook to POST /voice at the HTTPS origin. No outbound trigger is enabled.
Use Python 3.12, pip install -r requirements.txt, then run python preflight.py https://YOUR-HOST (enter token privately). This checks rejection, signature, TwiML and WSS host only.
Set LLM_API_KEY only for a free provider you have approved. See .env.example for the Groq defaults. Run python MODEL_CHECK.py to test two synthetic prompts. A configured phone turn may send up to 300 characters to the provider. Use fictional test calls with consent.
Practice never uses the external provider. Verify a real incoming call, quick test, interruption, a paraphrase, hang-up, and reconnect. Test cold starts before judging. Checkpoints on ephemeral disk can reset. Do not promise persistent memory after a restart.
