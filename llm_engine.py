import subprocess

def ask_llm(prompt, model="llama3"):

    try:
        proc = subprocess.run(
            ["ollama", "run", model],
            input=prompt.encode("utf-8"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=60
        )

        output = proc.stdout.decode().strip()

        if not output:
            return "⚠️ No response from AI"

        return output

    except subprocess.TimeoutExpired:
        return "⚠️ AI timed out"

    except Exception as e:
        return f"LLM error: {e}"