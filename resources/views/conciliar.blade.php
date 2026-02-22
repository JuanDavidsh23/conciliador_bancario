<form action="/conciliar" method="POST" enctype="multipart/form-data">
    @csrf

    <label>MOVIMIENTO:</label>
    <input type="file" name="movimiento" required>

    <br><br>

    <label>BANCO:</label>
    <input type="file" name="banco" required>

    <br><br>

    <button type="submit">Conciliar</button>
</form>