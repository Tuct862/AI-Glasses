const uploadInput = document.getElementById("upload-input");
const preview = document.getElementById("preview");
const captionEl = document.getElementById("caption");
const alertEl = document.getElementById("alert");
const audioEl = document.getElementById("audio");
const loading = document.getElementById("loading");
const resultBox = document.getElementById("result");

const API_URL = "http://127.0.0.1:8000/analyze";

uploadInput.onchange = async (e) => {
  const file = e.target.files[0];
  if (!file) return;

  // ✅ Hiển thị ảnh preview ngay sau khi chọn
  const reader = new FileReader();
  reader.onload = (event) => {
    preview.src = event.target.result;
    preview.classList.remove("hidden");
  };
  reader.readAsDataURL(file);

  // 🔄 Gửi ảnh lên server
  await sendImage(file);
};

async function sendImage(file) {
  const formData = new FormData();
  formData.append("image", file);

  loading.classList.remove("hidden");
  resultBox.classList.add("hidden");

  try {
    const res = await fetch(API_URL, {
      method: "POST",
      body: formData,
    });

    if (!res.ok) throw new Error("Server error");

    const data = await res.json();

    // 🧠 Hiển thị kết quả
    captionEl.textContent = data.caption || "Không có mô tả.";
    alertEl.textContent = data.alert || "Không có cảnh báo.";
    alertEl.style.color =
      data.danger_level === "high"
        ? "red"
        : data.danger_level === "medium"
        ? "orange"
        : "green";

    if (data.audio_url) {
      audioEl.src = API_URL.replace("/analyze", "") + data.audio_url;
      audioEl.play();
    }

    resultBox.classList.remove("hidden");
  } catch (error) {
    console.error("❌ Lỗi khi gửi ảnh:", error);
    alert("Đã xảy ra lỗi khi xử lý ảnh!");
  } finally {
    loading.classList.add("hidden");
  }
}
//python -m http.server 8080
//http://localhost:8080/capture.html