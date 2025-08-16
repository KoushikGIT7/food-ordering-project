// FlavorExpress Cart Management JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Initialize cart functionality
    initializeCart();
    
    // Add loading states to forms
    initializeFormLoadingStates();
    
    // Add quantity validation
    initializeQuantityValidation();
});

function initializeCart() {
    // Add to cart forms
    const addToCartForms = document.querySelectorAll('form[action*="add_to_cart"]');
    addToCartForms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const button = form.querySelector('button[type="submit"]');
            const originalText = button.innerHTML;
            
            // Add loading state
            button.innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i>Adding...';
            button.disabled = true;
            
            // Re-enable after a short delay (form will redirect)
            setTimeout(() => {
                button.innerHTML = originalText;
                button.disabled = false;
            }, 2000);
        });
    });
    
    // Update cart forms
    const updateCartForms = document.querySelectorAll('form[action*="update_cart"]');
    updateCartForms.forEach(form => {
        const quantityInput = form.querySelector('input[name="quantity"]');
        const updateButton = form.querySelector('button[type="submit"]');
        
        if (quantityInput && updateButton) {
            // Auto-submit on quantity change
            quantityInput.addEventListener('change', function() {
                // Add loading state
                updateButton.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
                updateButton.disabled = true;
                
                // Submit form
                form.submit();
            });
        }
    });
}

function initializeFormLoadingStates() {
    // Checkout form
    const checkoutForm = document.getElementById('checkoutForm');
    if (checkoutForm) {
        checkoutForm.addEventListener('submit', function(e) {
            const submitButton = checkoutForm.querySelector('button[type="submit"]');
            const originalText = submitButton.innerHTML;
            
            // Validate required fields
            const requiredFields = checkoutForm.querySelectorAll('input[required], textarea[required]');
            let isValid = true;
            
            requiredFields.forEach(field => {
                if (!field.value.trim()) {
                    isValid = false;
                    field.classList.add('is-invalid');
                } else {
                    field.classList.remove('is-invalid');
                }
            });
            
            if (!isValid) {
                e.preventDefault();
                showAlert('Please fill in all required fields', 'error');
                return;
            }
            
            // Add loading state
            submitButton.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Placing Order...';
            submitButton.disabled = true;
            
            // Disable form to prevent double submission
            const formElements = checkoutForm.querySelectorAll('input, textarea, button');
            formElements.forEach(element => {
                element.disabled = true;
            });
        });
    }
}

function initializeQuantityValidation() {
    // Quantity inputs
    const quantityInputs = document.querySelectorAll('input[type="number"][name="quantity"]');
    quantityInputs.forEach(input => {
        input.addEventListener('change', function() {
            const value = parseInt(this.value);
            const min = parseInt(this.getAttribute('min')) || 0;
            const max = parseInt(this.getAttribute('max')) || 100;
            
            if (value < min) {
                this.value = min;
                showAlert(`Minimum quantity is ${min}`, 'warning');
            } else if (value > max) {
                this.value = max;
                showAlert(`Maximum quantity is ${max}`, 'warning');
            }
        });
    });
    
    // Quantity selects
    const quantitySelects = document.querySelectorAll('select[name="quantity"]');
    quantitySelects.forEach(select => {
        select.addEventListener('change', function() {
            // Add visual feedback
            this.classList.add('border-primary');
            setTimeout(() => {
                this.classList.remove('border-primary');
            }, 1000);
        });
    });
}

function showAlert(message, type = 'info') {
    // Create alert element
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type === 'error' ? 'danger' : type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    // Insert at the top of the container
    const container = document.querySelector('.container');
    if (container) {
        container.insertBefore(alertDiv, container.firstChild);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (alertDiv.parentNode) {
                alertDiv.remove();
            }
        }, 5000);
    }
}

// Search functionality
function initializeSearch() {
    const searchForm = document.querySelector('form[action*="search"]');
    if (searchForm) {
        const searchInput = searchForm.querySelector('input[name="q"]');
        const searchButton = searchForm.querySelector('button[type="submit"]');
        
        searchForm.addEventListener('submit', function(e) {
            const query = searchInput.value.trim();
            if (query.length < 2) {
                e.preventDefault();
                showAlert('Please enter at least 2 characters to search', 'warning');
                searchInput.focus();
                return;
            }
            
            // Add loading state
            searchButton.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
            searchButton.disabled = true;
        });
    }
}

// Initialize search when DOM is ready
document.addEventListener('DOMContentLoaded', initializeSearch);

// Remove item confirmation
function confirmRemoveItem(itemName) {
    return confirm(`Are you sure you want to remove "${itemName}" from your cart?`);
}

// Add remove item confirmation to remove links
document.addEventListener('DOMContentLoaded', function() {
    const removeLinks = document.querySelectorAll('a[href*="remove_from_cart"]');
    removeLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            const row = this.closest('.row');
            const itemName = row ? row.querySelector('h6')?.textContent?.trim() : 'this item';
            
            if (!confirmRemoveItem(itemName)) {
                e.preventDefault();
            }
        });
    });
});

// Smooth scrolling for anchor links
document.addEventListener('DOMContentLoaded', function() {
    const anchorLinks = document.querySelectorAll('a[href^="#"]');
    anchorLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            const targetId = this.getAttribute('href').substring(1);
            const targetElement = document.getElementById(targetId);
            
            if (targetElement) {
                e.preventDefault();
                targetElement.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
});

// Auto-hide alerts after 5 seconds
document.addEventListener('DOMContentLoaded', function() {
    const alerts = document.querySelectorAll('.alert:not(.alert-dismissible)');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '0';
            alert.style.transition = 'opacity 0.5s ease';
            setTimeout(() => {
                if (alert.parentNode) {
                    alert.remove();
                }
            }, 500);
        }, 5000);
    });
});
