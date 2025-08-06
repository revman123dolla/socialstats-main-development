$(document).ready(function(){
    var minimumDateValue = $('#date-limit').val();
    var minimumDate = new Date(minimumDateValue);

    $('#start-date').datepicker({
        dateFormat: 'mm/dd/yy',
        dateOnly: true,
        autoclose: true,
        minDate: minimumDate,
        maxDate: "+0m +0w",
        onSelect: function(selectedDate) {
            var endDatePicker = $('#end-date');
            var endDate = endDatePicker.datepicker('getDate');
            endDatePicker.datepicker('option', 'minDate', selectedDate);
            if (endDate && endDate < new Date(selectedDate)) {
                endDatePicker.datepicker('setDate', new Date());
            }
        }

    });

    $('#end-date').datepicker({
        dateFormat: 'mm/dd/yy',
        dateOnly: true,
        autoclose: true,
        minDate: minimumDate,
        maxDate: "+0m +0w"
    });

    var datesSelected = false;

    $('.time-value').click(function(event){
        event.preventDefault();
        
        var selectedTimeframe = $(this).text();

        $('.filter-time').text(selectedTimeframe);

        datesSelected = false;

        if (selectedTimeframe === 'Custom') {
            $('#date-range-selector').show(); 
            $('#date-range-selector-btn').show();
        } else {
            $('#date-range-selector').hide();
            $('#date-range-selector-btn').hide();

            $.ajax({
                url: '/update_timeframe',
                type: 'POST',
                data: JSON.stringify({ 'timeframe': selectedTimeframe }),
                contentType: 'application/json;charset=UTF-8',
                success: function(response) {
                    window.location.reload();
                },
                error: function(error) {
                    console.log(error);
                }
            });
        }
    });

    $('#start-date, #end-date').change(function() {
        var startDateSelected = $('#start-date').val() !== '';
        var endDateSelected = $('#end-date').val() !== '';
        datesSelected = startDateSelected && endDateSelected;
    });

    $('#date-range-selector-btn').click(function() {
        if (datesSelected) {
            var requestData = {
                'timeframe': 'Custom',
                'start_date': $('#start-date').val(),
                'end_date': $('#end-date').val()
            };
    
            $.ajax({
                url: '/update_timeframe',
                type: 'POST',
                data: JSON.stringify(requestData),
                contentType: 'application/json;charset=UTF-8',
                success: function(response) {
                    window.location.reload();
                },
                error: function(error) {
                    console.log(error);
                }
            });
        }
    });
    
});
