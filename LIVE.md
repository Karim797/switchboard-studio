# The Last Switchboard | Railway RC30 (deployed source branch)
https://voice-rc30-production.up.railway.app/
https://github.com/Karim797/switchboard-studio/tree/release/voice-rc30

1. Confirm free Twilio credit, ConversationRelay access and a judge-accessible number. No paid calls. Recheck Railway credit and uptime before judging. Free trial availability is temporary.
2. Open Railway → the-last-switchboard → voice-rc30 → Variables. Replace the synthetic TWILIO_AUTH_TOKEN with your account token and add LLM_API_KEY for approved free Groq access. PUBLIC_URL, LLM_BASE_URL and LLM_MODEL were set. Apply the changes. Keep one instance because tickets are held in process. The local database may reset.
3. From the repository root install Python dependencies with python -m pip install -r requirements.txt and run python MODEL_CHECK.py locally. Enter the Groq key privately. Then run python preflight.py https://voice-rc30-production.up.railway.app and enter your Twilio token privately. Never include credentials in recordings, screenshots, commits or chat.
4. Set the number's incoming Voice webhook to HTTPS POST https://voice-rc30-production.up.railway.app/voice. Make a consented test call using fictional facts. Check interruption, rephrasing, DTMF and hang-up. Confirm model routing from your provider usage without exposing caller content. Record a real call under three minutes for public YouTube. Supply the working number, code branch and video at https://twilio.devpost.com/. Check https://twilio.devpost.com/rules.
