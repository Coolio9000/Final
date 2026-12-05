function render_chessboard() {
    $.ajax({
        url: "chessboard.json",
        success: function(data) {
            createChessboard(data);
        }
    });
}

function createChessboard(data) {
    var table = $("<table>");

    for (var i = 0; i < data.chessboard.length; i++) {
        var row = $("<tr>");
        var rowLabel = $("<th>");
        rowLabel.html(8 - i);
        row.append(rowLabel);

        for (var square in data.chessboard[i]) {
            var cell = $("<td>");

            cell.attr("id", square);
            cell.html(data.chessboard[i][square]);

            row.append(cell);
        }

        table.append(row);
    }

    var labelRow = $("<tr>");
    var emptyLabel = $("<th>");
    labelRow.append(emptyLabel);
    var columns = ["a", "b", "c", "d", "e", "f", "g", "h"];

    for (var i = 0; i < columns.length; i++) {
        var columnLabel = $("<th>");
        columnLabel.html(columns[i]);

        labelRow.append(columnLabel);
    }

    table.append(labelRow);
    $("#chessboard").append(table);
}

function movePiece() {
    var src = $("#src").val();
    var dst = $("#dst").val();

    $("#" + dst).html($("#" + src).html());
    $("#" + src).html("&nbsp;");
}