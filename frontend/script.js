// Lấy các element từ HTML
const chatBox = document.getElementById('chat-box');
const userInput = document.getElementById('user-input');
const sendBtn = document.getElementById('send-btn');

// --- CẤU HÌNH QUAN TRỌNG ---
// Thay thế 'localhost' bằng địa chỉ IP của máy tính đang chạy backend
const API_URL = 'http://localhost:8000/api/v1/chat/query'; 

// Mảng để lưu trữ lịch sử hội thoại
let chatHistory = [];

// Hàm thêm tin nhắn vào giao diện
function addMessage(text, sender) {
    const messageElement = document.createElement('div');
    messageElement.classList.add('message', sender);
    
    const pElement = document.createElement('p');
    pElement.innerText = text;
    messageElement.appendChild(pElement);
    
    chatBox.appendChild(messageElement);
    chatBox.scrollTop = chatBox.scrollHeight; // Tự động cuộn xuống tin nhắn mới nhất
    return pElement; // Trả về element <p> để cập nhật streaming
}

// Hàm chính để gửi tin nhắn
async function sendMessage() {
    const question = userInput.value.trim();
    if (!question) return;

    // 1. Hiển thị tin nhắn của người dùng và thêm vào lịch sử
    addMessage(question, 'user');
    chatHistory.push({ role: 'user', content: question });
    userInput.value = '';

    // 2. Tạo một tin nhắn trống của AI để chuẩn bị nhận stream
    const aiMessageElement = addMessage("...", 'ai');
    aiMessageElement.innerText = ""; // Xóa dấu "..."
    
    let fullAiResponse = ""; // Biến để lưu trữ toàn bộ câu trả lời của AI

    try {
        // 3. Gửi yêu cầu đến backend (bao gồm câu hỏi và lịch sử chat)
        const response = await fetch(API_URL, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ 
                question: question, 
                history: chatHistory.slice(0, -1) // Gửi toàn bộ lịch sử trừ câu hỏi cuối cùng
            })
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        // 4. Đọc dữ liệu stream từ backend
        const reader = response.body.getReader();
        const decoder = new TextDecoder();

        while (true) {
            const { done, value } = await reader.read();
            if (done) break;
            
            const chunk = decoder.decode(value, { stream: true });
            fullAiResponse += chunk; // Nối chuỗi nhận được
            aiMessageElement.innerText = fullAiResponse; // Cập nhật giao diện theo thời gian thực
            chatBox.scrollTop = chatBox.scrollHeight;
        }

    } catch (error) {
        console.error("Lỗi khi gọi API:", error);
        aiMessageElement.innerText = "Xin lỗi, đã có lỗi xảy ra. Vui lòng thử lại.";
    } finally {
        // 5. Sau khi stream kết thúc, thêm toàn bộ câu trả lời của AI vào lịch sử
        chatHistory.push({ role: 'ai', content: fullAiResponse });
    }
}

// Gán sự kiện cho nút Gửi và phím Enter
sendBtn.addEventListener('click', sendMessage);
userInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        sendMessage();
    }
});