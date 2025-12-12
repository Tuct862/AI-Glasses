const video = document.getElementById("camera");
const captureBtn = document.getElementById("capture-btn");
const captionEl = document.getElementById("caption");
const alertEl = document.getElementById("alert");
const audioEl = document.getElementById("audio");
const loadingEl = document.getElementById("loading");
const resultBox = document.getElementById("result");
const previewEl = document.getElementById("preview");

// ⚙️ Địa chỉ API backend Flask
const API_URL = "http://127.0.0.1:8000/analyze";

// 🧠 Trạng thái toàn cục
let lastFrameData = null; // Lưu ảnh trước đó để so sánh
let isSending = false; // Tránh gửi chồng ảnh
let running = false; // Trạng thái giám sát
const CHANGE_THRESHOLD = 15; // Ngưỡng thay đổi (%) để coi là có chuyển động
const CHECK_INTERVAL = 1000; // Kiểm tra mỗi 1 giây

captureBtn.disabled = true;

// 🚀 Khởi động camera
async function startCamera() {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ video: true });
    video.srcObject = stream;
    video.onloadedmetadata = () => {
      captureBtn.disabled = false;
      video.play();
    };
  } catch (err) {
    console.error("❌ Không thể truy cập camera:", err);
    alert("Không thể truy cập camera. Hãy kiểm tra quyền truy cập!");
  }
}

// 📤 Gửi ảnh lên backend Flask
async function sendImage(blob, previewDataUrl) {
  if (isSending) return; // Nếu đang gửi thì bỏ qua
  isSending = true;

  const formData = new FormData();
  formData.append("image", blob);

  // Hiển thị preview và loading
  previewEl.src = previewDataUrl;
  resultBox.classList.remove("hidden");
  loadingEl.classList.remove("hidden");

  try {
    const res = await fetch(API_URL, { method: "POST", body: formData });
    if (!res.ok) throw new Error(`Server lỗi: ${res.status}`);

    const data = await res.json();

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
      audioEl.load();
      audioEl.oncanplaythrough = () =>
        audioEl.play().catch(() => console.warn("Không thể phát âm thanh"));
    }
  } catch (err) {
    console.error("❌ Lỗi khi gửi ảnh:", err);
    alertEl.textContent = "Lỗi khi gửi ảnh!";
    alertEl.style.color = "red";
  } finally {
    loadingEl.classList.add("hidden");
    isSending = false;
  }
}

// 🧠 Tính mức độ khác biệt giữa 2 frame ảnh
function calculateFrameDifference(frame1, frame2) {
  const len = frame1.data.length;
  let diffSum = 0;

  for (let i = 0; i < len; i += 4) {
    const r = Math.abs(frame1.data[i] - frame2.data[i]);
    const g = Math.abs(frame1.data[i + 1] - frame2.data[i + 1]);
    const b = Math.abs(frame1.data[i + 2] - frame2.data[i + 2]);
    diffSum += (r + g + b) / 3;
  }

  const avgDiff = (diffSum / (frame1.width * frame1.height)) / 255 * 100;
  return avgDiff;
}

// 🎥 Theo dõi camera liên tục và phát hiện thay đổi
function monitorCamera() {
  const canvas = document.createElement("canvas");
  const ctx = canvas.getContext("2d");

  const loop = () => {
    if (!running) return;

    // Nếu camera chưa sẵn sàng → bỏ qua vòng này
    if (video.videoWidth === 0 || video.videoHeight === 0) {
      requestAnimationFrame(loop);
      return;
    }

    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
    const currentFrame = ctx.getImageData(0, 0, canvas.width, canvas.height);

    // ✅ Clone frame để tránh reference trùng
    const cloneFrame = new ImageData(
      new Uint8ClampedArray(currentFrame.data),
      currentFrame.width,
      currentFrame.height
    );

    // Lần đầu tiên thì gửi luôn
    if (!lastFrameData) {
      lastFrameData = cloneFrame;
      sendCurrentFrame(canvas);
    } else {
      const diff = calculateFrameDifference(cloneFrame, lastFrameData);
      console.log(`📊 Mức thay đổi: ${diff.toFixed(2)}%`);

      if (diff > CHANGE_THRESHOLD && !isSending) {
        console.log("⚡ Có thay đổi đáng kể — gửi ảnh mới");
        lastFrameData = cloneFrame;
        sendCurrentFrame(canvas);
      }
    }

    // Lặp lại sau mỗi CHECK_INTERVAL
    setTimeout(() => requestAnimationFrame(loop), CHECK_INTERVAL);
  };

  loop();
}

// 🖼️ Gửi frame hiện tại
function sendCurrentFrame(canvas) {
  const previewDataUrl = canvas.toDataURL("image/jpeg");
  canvas.toBlob(
    (blob) => {
      if (blob) sendImage(blob, previewDataUrl);
    },
    "image/jpeg",
    0.8
  );
}

// 🔁 Nút bắt đầu / dừng giám sát
captureBtn.onclick = () => {
  if (running) {
    running = false;
    captureBtn.textContent = "▶️ Bắt đầu giám sát";
    console.log("⏹️ Đã dừng giám sát camera");
  } else {
    running = true;
    captureBtn.textContent = "⏸️ Dừng giám sát";
    console.log("📸 Bắt đầu giám sát thay đổi trong camera");
    monitorCamera();
  }
};

// 🚦 Tự động khởi động camera khi load trang
startCamera();
