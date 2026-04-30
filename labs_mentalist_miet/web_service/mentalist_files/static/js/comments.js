document.addEventListener('DOMContentLoaded', function() {
    const commentsList = document.getElementById('comments-list');
    const usernameInput = document.getElementById('comment-username');
    const textInput = document.getElementById('comment-text');
    const submitBtn = document.getElementById('submit-comment');

    let lastCommentId = 0;

    function showNotification(message, isSuccess) {
        const oldNotification = document.querySelector('.notification');
        if (oldNotification) oldNotification.remove();

        const notification = document.createElement('div');
        notification.className = `notification ${isSuccess ? 'success' : 'error'}`;
        notification.innerHTML = `
            <div class="notification-content">
                <span>${message}</span>
            </div>
        `;
        document.body.appendChild(notification);

        setTimeout(() => notification.classList.add('show'), 10);
        setTimeout(() => {
            notification.classList.remove('show');
            setTimeout(() => notification.remove(), 300);
        }, 3000);
    }

    async function loadComments() {
        try {
            const response = await fetch('/api/comments/');
            const data = await response.json();

            if (data.success) {
                renderComments(data.comments);
            }
        } catch (error) {
            console.error('Ошибка загрузки:', error);
        }
    }

    function renderComments(comments) {
        if (comments.length === 0) {
            commentsList.innerHTML = '<div class="no-comments">Пока нет версий по делу. Добавьте первую гипотезу.</div>';
            return;
        }

        const newIds = comments.map(c => c.id);
        const existingIds = [...commentsList.querySelectorAll('.comment-item')].map(el => parseInt(el.dataset.id));

        let html = '';
        comments.forEach(comment => {
            const isNew = !existingIds.includes(comment.id);
            html += `
                <div class="comment-item ${isNew ? 'new' : ''}" data-id="${comment.id}">
                    <div class="comment-header">
                        <span class="comment-username">${escapeHtml(comment.username)}</span>
                        <span class="comment-date">${comment.created_at}</span>
                    </div>
                    <div class="comment-text">${escapeHtml(comment.text)}</div>
                </div>
            `;
        });

        commentsList.innerHTML = html;

        if (comments.length > 0) {
            lastCommentId = comments[0].id;
        }
    }

    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    async function addComment() {
        const username = usernameInput.value.trim();
        const text = textInput.value.trim();

        if (!username) {
            showNotification('Укажите позывной', false);
            return;
        }
        if (!text) {
            showNotification('Опишите гипотезу по делу', false);
            return;
        }

        submitBtn.disabled = true;
        submitBtn.textContent = 'Передача...';

        try {
            const response = await fetch('/api/comments/add/', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username: username, text: text })
            });

            const data = await response.json();

            if (data.success) {
                showNotification('Версия добавлена в архив CBI', true);
                textInput.value = '';
                loadComments();
            } else {
                showNotification(data.message, false);
            }
        } catch (error) {
            showNotification('Ошибка соединения', false);
        } finally {
            submitBtn.disabled = false;
            submitBtn.textContent = 'Передать в архив';
        }
    }

    submitBtn.addEventListener('click', addComment);
    textInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            addComment();
        }
    });

    loadComments();

    setInterval(loadComments, 3000);
});