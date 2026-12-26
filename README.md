# Ultron

A personal assistant: web app (`index.html`, `api/chat.js`) and a Python voice chatbot (`python/`, see its README).

## 1. Upload to GitHub
1. Unzip `ultron.zip`.
2. On github.com choose **New repository**, name it `ultron`, keep it **Private**, and create it.
3. Click **uploading an existing file**. Drag in the *contents* of the `ultron` folder (not the zip), then **Commit changes**.
4. Check that `index.html` is at the top level of the repository and `api/chat.js` is inside `api`.

Files starting with a dot are hidden. On a Mac press `Cmd + Shift + .` to see them before dragging.

## 2. Deploy on Vercel
1. Sign in at vercel.com with GitHub.
2. **Add New → Project**, then **Import** the `ultron` repository.
3. Framework Preset: **Other**. Leave the build settings empty and Root Directory as is.
4. Add environment variables:
   - `GROQ_API_KEY`: a **new** key from the Groq console
   - `USER_TOKENS`: one `name:token` per user, separated by commas. Tokens need 12+ characters (make one with `openssl rand -hex 16`)
   - `GROQ_MODEL` (optional): defaults to `openai/gpt-oss-20b`
5. Click **Deploy** and open the link.

After changing a variable, redeploy from the **Deployments** tab.

## 3. Test
- `what is the time`
- `add task test Ultron`
- **Speak** (use Chrome and allow the microphone)
- `give me three study tips` (after signing in with your token)

## Troubleshooting
- "Server is not configured": add both variables, then redeploy.
- "The AI is not available": see the function logs in Vercel.
- 404 page: `index.html` is not at the top level of the repository.

Never commit API keys.
