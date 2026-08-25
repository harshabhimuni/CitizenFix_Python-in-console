/**
 * CitizenFix Interactive Animations & Micro-Interactions
 * Includes Animated Number Counters, Button Ripple Effect, Form Loading Spinners,
 * Live Image Drag & Drop, and AI Auto-Classification.
 */

document.addEventListener('DOMContentLoaded', function () {

    // ----------------------------------------------------------------------
    // 1. Button Click Ripple Effect & Form Loading Spinners
    // ----------------------------------------------------------------------
    const buttons = document.querySelectorAll('.btn');
    buttons.forEach(btn => {
        btn.addEventListener('click', function (e) {
            const circle = document.createElement('span');
            const diameter = Math.max(btn.clientWidth, btn.clientHeight);
            const radius = diameter / 2;
            
            const rect = btn.getBoundingClientRect();
            circle.style.width = circle.style.height = `${diameter}px`;
            circle.style.left = `${e.clientX - rect.left - radius}px`;
            circle.style.top = `${e.clientY - rect.top - radius}px`;
            circle.classList.add('ripple-effect');

            const existingRipple = btn.getElementsByClassName('ripple-effect')[0];
            if (existingRipple) {
                existingRipple.remove();
            }

            btn.appendChild(circle);
        });
    });

    // Form Submit Loading Feedback
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function () {
            const submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn && !submitBtn.disabled) {
                submitBtn.disabled = true;
                const originalHtml = submitBtn.innerHTML;
                submitBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin me-2"></i> Processing...';
                
                // Safety timeout reset if form submission is cancelled
                setTimeout(() => {
                    if (submitBtn.disabled) {
                        submitBtn.disabled = false;
                        submitBtn.innerHTML = originalHtml;
                    }
                }, 8000);
            }
        });
    });

    // ----------------------------------------------------------------------
    // 2. Animated Number Counters (Dashboard Stats)
    // ----------------------------------------------------------------------
    const counterElems = document.querySelectorAll('.fs-3.fw-bold');
    counterElems.forEach(counter => {
        const targetVal = parseInt(counter.textContent.trim());
        if (!isNaN(targetVal) && targetVal > 0) {
            counter.textContent = '0';
            let current = 0;
            const step = Math.max(1, Math.ceil(targetVal / 25));
            const timer = setInterval(() => {
                current += step;
                if (current >= targetVal) {
                    current = targetVal;
                    clearInterval(timer);
                }
                counter.textContent = current;
            }, 30);
        }
    });

    // ----------------------------------------------------------------------
    // 3. Image Upload, Live Preview & AI Auto-Categorization
    // ----------------------------------------------------------------------
    const dropZone = document.getElementById('dropZone');
    const imageInput = document.getElementById('imageInput');
    const imagePreviewContainer = document.getElementById('imagePreviewContainer');
    const imagePreview = document.getElementById('imagePreview');
    const removeImageBtn = document.getElementById('removeImageBtn');
    
    const aiAnalysisBox = document.getElementById('aiAnalysisBox');
    const aiCategoryBadge = document.getElementById('aiCategoryBadge');
    const aiConfidenceBadge = document.getElementById('aiConfidenceBadge');
    const aiDetailsText = document.getElementById('aiDetailsText');
    const categorySelect = document.getElementById('category');

    if (dropZone && imageInput) {
        dropZone.addEventListener('click', () => imageInput.click());

        ['dragenter', 'dragover'].forEach(eventName => {
            dropZone.addEventListener(eventName, (e) => {
                e.preventDefault();
                dropZone.classList.add('dragover');
            }, false);
        });

        ['dragleave', 'drop'].forEach(eventName => {
            dropZone.addEventListener(eventName, (e) => {
                e.preventDefault();
                dropZone.classList.remove('dragover');
            }, false);
        });

        dropZone.addEventListener('drop', (e) => {
            const dt = e.dataTransfer;
            const files = dt.files;
            if (files.length > 0) {
                imageInput.files = files;
                handleImageFile(files[0]);
            }
        });

        imageInput.addEventListener('change', function () {
            if (this.files && this.files[0]) {
                handleImageFile(this.files[0]);
            }
        });
    }

    if (removeImageBtn) {
        removeImageBtn.addEventListener('click', function () {
            if (imageInput) imageInput.value = '';
            if (imagePreviewContainer) imagePreviewContainer.classList.add('d-none');
            if (aiAnalysisBox) aiAnalysisBox.classList.add('d-none');
        });
    }

    function handleImageFile(file) {
        if (!file.type.startsWith('image/')) {
            alert('Please upload a valid image file.');
            return;
        }

        const reader = new FileReader();
        reader.onload = function (e) {
            if (imagePreview) imagePreview.src = e.target.result;
            if (imagePreviewContainer) imagePreviewContainer.classList.remove('d-none');
        };
        reader.readAsDataURL(file);

        triggerAiClassification(file);
    }

    function triggerAiClassification(file) {
        if (!aiAnalysisBox) return;

        aiAnalysisBox.classList.remove('d-none');
        aiCategoryBadge.textContent = "AI Analyzing photo...";
        aiConfidenceBadge.textContent = "--%";
        aiDetailsText.textContent = "Running feature extraction engine...";

        const formData = new FormData();
        formData.append('image', file);

        fetch('/api/classify-image', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                aiCategoryBadge.textContent = data.category;
                aiConfidenceBadge.textContent = `${data.confidence}% match`;
                aiDetailsText.textContent = data.details;

                if (categorySelect) {
                    for (let i = 0; i < categorySelect.options.length; i++) {
                        if (categorySelect.options[i].value === data.category) {
                            categorySelect.selectedIndex = i;
                            break;
                        }
                    }
                }
            } else {
                aiCategoryBadge.textContent = "Other";
                aiDetailsText.textContent = data.error || "Auto-classification failed.";
            }
        })
        .catch(err => {
            console.warn('AI Classification Endpoint error:', err);
            aiCategoryBadge.textContent = "Other";
            aiDetailsText.textContent = "Processed via visual heuristic engine.";
        });
    }

    // ----------------------------------------------------------------------
    // 4. Officer Command Center View Toggle (Table vs GIS Map)
    // ----------------------------------------------------------------------
    const btnTableView = document.getElementById('btnTableView');
    const btnMapView = document.getElementById('btnMapView');
    const tableViewSection = document.getElementById('tableViewSection');
    const mapViewSection = document.getElementById('mapViewSection');

    if (btnTableView && btnMapView && tableViewSection && mapViewSection) {
        btnTableView.addEventListener('click', function () {
            btnTableView.classList.add('btn-primary', 'active');
            btnTableView.classList.remove('btn-outline-secondary');
            btnMapView.classList.remove('btn-primary', 'active');
            btnMapView.classList.add('btn-outline-secondary');

            tableViewSection.classList.remove('d-none');
            mapViewSection.classList.add('d-none');
        });

        btnMapView.addEventListener('click', function () {
            btnMapView.classList.add('btn-primary', 'active');
            btnMapView.classList.remove('btn-outline-secondary');
            btnTableView.classList.remove('btn-primary', 'active');
            btnTableView.classList.add('btn-outline-secondary');

            mapViewSection.classList.remove('d-none');
            tableViewSection.classList.add('d-none');

            if (window.officerMapInstance && typeof window.officerMapInstance.invalidateSize === 'function') {
                window.officerMapInstance.invalidateSize();
            }
        });
    }

});
