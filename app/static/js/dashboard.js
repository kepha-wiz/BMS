$(document).ready(function() {
    // Auto-refresh dashboard data every 30 seconds
    setInterval(function() {
        refreshDashboardData();
    }, 30000);

    $('[data-toggle="tooltip"').tooltip();

    checkNotifications();
});

function refreshDashboardData() {
    location.reload();
}

function checkNotifications() {
    const currentPath = window.location.pathname;

    if (currentPath === '/' 
        // Check for low stock items
        const lowStockItems = $('.badge-danger').length;

        if (lowStockItems > 0) {
            showNotification('warning', `You have ${lowStockItems} items with low stock!`);
        }
    }
}

function showNotification(type, message) {
    // Create notification element
    const notification = $(`
        <div class="alert alert-${type} alert-dismissible fade show position-fixed" style="top: 70px; right: 20px; z-index: 1050; max-width: 300px;" role="alert">
            ${message}
            <button type="button" class="close" data-dismiss="alert" aria-label="Close">
                <span aria-hidden="true">&times;</span>
            </button>
        </div>
    `);

    // Add to body
    $('body').append(notification);

    // Auto-dismiss after 5 seconds
    setTimeout(function() {
        notification.alert('close');
    }, 5000);
}

// Handle form submissions with AJAX
function submitFormWithAjax(formElement, successCallback) {
    const form = $(formElement);
    const url = form.attr('action');
    const method = form.attr('method');

    $.ajax({
        url: url,
        method: method,
        data: form.serialize(),
        success: function(response) {
            if (successCallback) {
                successCallback(response);
            } else {
                // Default behavior: reload the page
                location.reload();
            }
        },
        error: function(xhr) {
            // Show error message
            showNotification('danger', xhr.responseJSON.message 
        }
    });
}

// Initialize DataTables with responsive design
function initializeDataTable(tableId, options = {}) {
    const defaultOptions = {
        responsive: true,
        pageLength: 10,
        lengthMenu: [[5, 10, 25, 50, -1], [5, 10, 25, 50, "All"]]
    };

    const mergedOptions = $.extend(true, defaultOptions, options);

    $(`#${tableId}`).DataTable(mergedOptions);
}

// Format currency values
function formatCurrency(value) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'UGX'
    }).format(value);
}


function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}
