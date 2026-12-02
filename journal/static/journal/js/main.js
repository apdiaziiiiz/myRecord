(function () {
    function createRemoveButton(label) {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'media-remove-btn';
        btn.setAttribute('aria-label', label);
        btn.title = 'Remove';
        btn.innerHTML = '<i class="fas fa-times"></i>';
        return btn;
    }

    function addImageThumb(container, imgData, altText, onDelete) {
        if (!container || !imgData || !imgData.url) return;
        const thumb = document.createElement('div');
        thumb.className = 'existing-image-thumb';
        if (imgData.id !== undefined && imgData.id !== null) {
            thumb.dataset.imageId = String(imgData.id);
        }

        const imageEl = document.createElement('img');
        imageEl.src = imgData.url;
        imageEl.alt = altText || 'Attached photo';
        thumb.appendChild(imageEl);

        const removeBtn = createRemoveButton('Remove photo');
        removeBtn.addEventListener('click', () => onDelete('image', imgData.id, thumb, removeBtn));
        thumb.appendChild(removeBtn);

        container.appendChild(thumb);
    }

    function upsertAvItem(container, mediaType, url, onDelete) {
        if (!container || !url) return;
        let item = container.querySelector(`.existing-av-item[data-media-type="${mediaType}"]`);
        if (!item) {
            item = document.createElement('div');
            item.className = 'existing-av-item';
            item.dataset.mediaType = mediaType;
            container.appendChild(item);
        }
        item.innerHTML = '';

        const removeBtn = createRemoveButton(`Remove ${mediaType}`);
        removeBtn.addEventListener('click', () => onDelete(mediaType, null, item, removeBtn));
        item.appendChild(removeBtn);

        const label = document.createElement('div');
        label.className = 'existing-av-label';
        const iconClass = mediaType === 'audio' ? 'fa-microphone' : 'fa-video';
        const labelText = mediaType === 'audio' ? 'Audio Recording' : 'Video Memory';
        label.innerHTML = `<i class="fas ${iconClass}"></i> <span>${labelText}</span>`;
        item.appendChild(label);

        const mediaEl = document.createElement(mediaType === 'audio' ? 'audio' : 'video');
        mediaEl.controls = true;
        mediaEl.preload = 'metadata';
        mediaEl.src = url;
        item.appendChild(mediaEl);
    }

    function bindExistingMedia(imagesContainer, avContainer, onDelete) {
        if (imagesContainer) {
            imagesContainer.querySelectorAll('.existing-image-thumb').forEach(thumb => {
                const btn = thumb.querySelector('.media-remove-btn');
                if (btn) {
                    btn.addEventListener('click', () => {
                        onDelete('image', thumb.dataset.imageId, thumb, btn);
                    });
                }
            });
        }
        if (avContainer) {
            avContainer.querySelectorAll('.existing-av-item').forEach(item => {
                const btn = item.querySelector('.media-remove-btn');
                if (btn) {
                    btn.addEventListener('click', () => {
                        onDelete(item.dataset.mediaType, null, item, btn);
                    });
                }
            });
        }
    }

    async function deleteMedia({ url, csrfToken, mediaType, imageId, element, button, onStatus }) {
        if (!url) return;
        if (button) button.disabled = true;

        try {
            const response = await fetch(url, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrfToken,
                },
                body: JSON.stringify({
                    media_type: mediaType,
                    image_id: imageId || null,
                }),
            });
            const result = await response.json();
            if (response.ok && result.status === 'success') {
                if (element) element.remove();
                if (mediaType === 'audio' || mediaType === 'video') {
                    const pill = document.getElementById(mediaType === 'audio' ? 'pill-audio' : 'pill-video');
                    if (pill) {
                        pill.classList.remove('has-file');
                        const span = pill.querySelector('span');
                        if (span) {
                            span.textContent = mediaType === 'audio' ? 'Attach Audio' : 'Attach Video';
                        }
                    }
                }
                if (onStatus) {
                    onStatus('<i class="fas fa-check" style="color:#8b5cf6;"></i> Media removed');
                }
            } else {
                if (button) button.disabled = false;
                if (onStatus) {
                    onStatus('<i class="fas fa-triangle-exclamation" style="color:#ef4444;"></i> Remove failed');
                }
            }
        } catch (error) {
            if (button) button.disabled = false;
            if (onStatus) {
                onStatus('<i class="fas fa-triangle-exclamation" style="color:#ef4444;"></i> Remove failed');
            }
            console.error('Media delete error:', error);
        }
    }

    window.MyRecordMedia = {
        addImageThumb,
        upsertAvItem,
        bindExistingMedia,
        deleteMedia,
    };
})();
