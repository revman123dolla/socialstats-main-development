$(document).ready(function() {
    new DataTable('#admin-table', {
        columnDefs: [
            { orderable: false, targets: [0, 1, -1] }
        ],
        pageLength: 50,
        order: [['0', 'asc']],
        lengthMenu: [
            [25, 50, 100, -1],
            [25, 50, 100, 'All']
        ]
    }); 

    $('#admin-table tbody').on('click', 'tr', function() {
        var form = $(this).find('form');
        if (form.length && !$(event.target).is('button, a, img')) {
            form.submit();
        }
    });
});
