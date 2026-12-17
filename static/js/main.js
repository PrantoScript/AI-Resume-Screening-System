/* Small UI helpers: mobile menu, drag & drop, word counter, loading spinner, animated result */
document.addEventListener("DOMContentLoaded", () => {

  // ---- mobile sidebar toggle
  const sidebar = document.getElementById("sidebar");
  const menuBtn = document.getElementById("menuBtn");
  if (menuBtn) {
    menuBtn.addEventListener("click", (e) => { e.stopPropagation(); sidebar.classList.toggle("open"); });
    document.addEventListener("click", (e) => { if (!sidebar.contains(e.target)) sidebar.classList.remove("open"); });
  }

  // ---- upload form
  const form = document.getElementById("analyzeForm");
  if (form) {
    const zone = document.getElementById("dropZone");
    const input = document.getElementById("resumeInput");
    const nameBox = document.getElementById("fileName");
    const jd = document.getElementById("job_description");
    const count = document.getElementById("wordCount");

    const showFile = () => {
      if (input.files.length) {
        nameBox.innerHTML = '<i class="bi bi-file-earmark-pdf-fill"></i> ' + input.files[0].name;
        zone.classList.add("has-file");
      } else { nameBox.textContent = ""; zone.classList.remove("has-file"); }
    };

    document.getElementById("chooseBtn").addEventListener("click", (e) => { e.stopPropagation(); input.click(); });
    zone.addEventListener("click", () => input.click());
    input.addEventListener("change", showFile);

    ["dragenter", "dragover"].forEach(ev => zone.addEventListener(ev, (e) => { e.preventDefault(); zone.classList.add("dragover"); }));
    ["dragleave", "drop"].forEach(ev => zone.addEventListener(ev, (e) => { e.preventDefault(); zone.classList.remove("dragover"); }));
    zone.addEventListener("drop", (e) => {
      const f = e.dataTransfer.files[0];
      if (f && f.name.toLowerCase().endsWith(".pdf")) {
        const dt = new DataTransfer(); dt.items.add(f); input.files = dt.files; showFile();
      } else { alert("Please drop a PDF file."); }
    });

    const updateCount = () => { const n = jd.value.trim() ? jd.value.trim().split(/\s+/).length : 0; count.textContent = n + " words"; };
    jd.addEventListener("input", updateCount); updateCount();

    document.getElementById("sampleJdBtn").addEventListener("click", () => {
      jd.value = "We are looking for a Python Developer to build web applications using Django and Flask. " +
        "Required skills: Python, Django, SQL, PostgreSQL, REST API, Git, Docker, AWS, HTML, CSS and JavaScript. " +
        "Experience with Agile, unit testing and CI/CD is a plus. Good communication and problem solving skills are expected.";
      updateCount();
    });

    form.addEventListener("submit", (e) => {
      if (!input.files.length) { e.preventDefault(); alert("Please choose a PDF resume first."); return; }
      if (jd.value.trim().split(/\s+/).length < 5) { e.preventDefault(); alert("Please enter a job description."); return; }
      const btn = document.getElementById("analyzeBtn");
      btn.disabled = true;
      btn.querySelector(".btn-label").classList.add("d-none");
      btn.querySelector(".btn-loading").classList.remove("d-none");
    });
  }

  // ---- animate result (score counter + bars)
  document.querySelectorAll("[data-count]").forEach(el => {
    const target = parseFloat(el.dataset.count); let cur = 0;
    const step = () => { cur += target / 40; if (cur >= target) cur = target; el.textContent = Math.round(cur) + "%"; if (cur < target) requestAnimationFrame(step); };
    step();
  });
  setTimeout(() => document.querySelectorAll("[data-width]").forEach(b => b.style.width = b.dataset.width + "%"), 100);
});
