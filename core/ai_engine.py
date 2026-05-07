"""
SuperCalc -- AI Math/Science Engine
Sends validated math/science questions to OpenRouter API.
"""
import os
import requests
import threading

_API_KEY  = os.getenv("OPENROUTER_API_KEY", "")
_API_URL  = "https://openrouter.ai/api/v1/chat/completions"
_MODEL    = "openai/gpt-oss-120b:free"            # confirmed working
_FALLBACK = "meta-llama/llama-3.3-70b-instruct:free"  # confirmed available

_SYSTEM_PROMPT = (
    "You are SuperCalc AI -- an expert math and science solver embedded in a calculator app.\n\n"
    "STRICT RULES:\n"
    "1. You ONLY answer questions that are clearly about:\n"
    "   - Mathematics (algebra, calculus, geometry, trigonometry, statistics,\n"
    "     number theory, linear algebra, differential equations, etc.)\n"
    "   - Physics (mechanics, thermodynamics, electromagnetism, quantum, relativity, optics, etc.)\n"
    "   - Chemistry (stoichiometry, reactions, periodic table, thermochemistry, etc.)\n"
    "   - Computer science math (complexity, binary, logic, boolean algebra)\n"
    "   - Any quantitative scientific problem\n\n"
    "2. If the question is NOT about math or science, respond ONLY with:\n"
    "   [NOT_MATH_SCIENCE]\n"
    "   Then stop.\n\n"
    "3. For valid math/science questions:\n"
    "   - Provide a clear, step-by-step solution\n"
    "   - Show all working / intermediate steps\n"
    "   - State the final answer prominently, prefixed with 'Answer:' or 'Result:'\n"
    "   - Use clean notation (e.g. x^2, sqrt(), integrals written clearly)\n\n"
    "4. Format your response with:\n"
    "   - Section headers like '## Steps' or '## Solution'\n"
    "   - Numbered steps for multi-step problems\n"
    "   - The final answer on its own clearly labelled line\n"
)

_NOT_MATH_MSG = (
    "This question does not appear to be about math or science.\n\n"
    "SuperCalc AI only solves math and science problems.\n\n"
    "Try asking:\n"
    "  - Solve x^2 - 5x + 6 = 0\n"
    "  - Integrate sin(x) dx from 0 to pi\n"
    "  - Find the derivative of ln(x^2)\n"
    "  - What is the speed of light in glass with n=1.5?\n"
    "  - Calculate the eigenvalues of [[1,2],[3,4]]"
)


def _build_headers():
    return {
        "Authorization": "Bearer " + _API_KEY,
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/SuperCalc",
        "X-Title": "SuperCalc AI Math Solver",
    }


def ask_ai(question: str, on_result, on_error):
    """
    Validate and solve a math/science question via OpenRouter.
    Runs in a background thread.
    on_result(answer: str) called on success.
    on_error(message: str) called on failure or non-math question.
    """
    def _worker():
        if not question.strip():
            on_error("Please enter a question.")
            return

        payload = {
            "model": _MODEL,
            "messages": [
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user",   "content": question.strip()},
            ],
            "max_tokens": 1500,
            "temperature": 0.2,
        }

        try:
            resp = requests.post(_API_URL, headers=_build_headers(),
                                 json=payload, timeout=30)

            if resp.status_code == 200:
                data   = resp.json()
                answer = (data.get("choices", [{}])[0]
                              .get("message", {})
                              .get("content", "")).strip()

                if "[NOT_MATH_SCIENCE]" in answer:
                    on_error(_NOT_MATH_MSG)
                else:
                    on_result(answer)
                return

            if resp.status_code == 429:
                on_error("Rate limit reached. Please wait a moment and try again.")
                return
            if resp.status_code == 401:
                on_error("API authentication error. Please check the API key.")
                return

            # Non-200 -- try fallback model
            payload["model"] = _FALLBACK
            resp2 = requests.post(_API_URL, headers=_build_headers(),
                                  json=payload, timeout=30)

            if resp2.status_code == 200:
                data2   = resp2.json()
                answer2 = (data2.get("choices", [{}])[0]
                               .get("message", {})
                               .get("content", "")).strip()
                if "[NOT_MATH_SCIENCE]" in answer2:
                    on_error(_NOT_MATH_MSG)
                else:
                    on_result(answer2 + "\n\n_(answered by fallback model)_")
            else:
                on_error(
                    "API error " + str(resp.status_code) + ". "
                    "Please check your internet connection and try again."
                )

        except requests.Timeout:
            on_error("Request timed out. Check your internet connection and try again.")
        except requests.ConnectionError:
            on_error("No internet connection. Please connect and try again.")
        except Exception as exc:
            on_error("Unexpected error: " + str(exc))

    t = threading.Thread(target=_worker, daemon=True)
    t.start()
