const API_BASE = "http://127.0.0.1:8000"; // Render deploy ke baad apna backend URL daalein

const btn = document.getElementById("checkBtn");
const statusMsg = document.getElementById("statusMsg");
const resultCard = document.getElementById("result");

function setStatus(msg) {
  if (!msg) {
    statusMsg.textContent = "";
    statusMsg.classList.add("hidden");
  } else {
    statusMsg.textContent = msg;
    statusMsg.classList.remove("hidden");
  }
}

btn.addEventListener("click", async () => {
  const fileInput = document.getElementById("resumeFile");
  const resumeFile = fileInput.files[0];
  const resume_text = document.getElementById("resume").value.trim();
  const jd_text = document.getElementById("jd").value.trim();

  setStatus("");
  if (!jd_text) return setStatus("Job Description fill karo.");
  if (!resumeFile && !resume_text) {
    return setStatus("Resume file upload karo ya text paste karo.");
  }

  btn.disabled = true;
  btn.textContent = "Checking...";

  try {
    let res;
    if (resumeFile) {
      const formData = new FormData();
      formData.append("resume_file", resumeFile);
      formData.append("jd_text", jd_text);
      res = await fetch(`${API_BASE}/api/match-file`, {
        method: "POST",
        body: formData,
      });
    } else {
      res = await fetch(`${API_BASE}/api/match`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ resume_text, jd_text }),
      });
    }

    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.detail || "Request failed");
    }

    document.getElementById("score").textContent = `${data.score}%`;
    document.getElementById("matched").textContent = (data.matched || []).join(", ") || "None";
    document.getElementById("missing").textContent = (data.missing || []).join(", ") || "None";
    resultCard.classList.remove("hidden");
  } catch (err) {
    setStatus(err.message || "Backend se connect nahi ho paya.");
  } finally {
    btn.disabled = false;
    btn.textContent = "Check Match Score";
  }
});