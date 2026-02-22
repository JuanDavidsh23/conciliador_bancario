<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Resultado de Conciliación</title>
    <style>
        table { width: 100%; border-collapse: collapse; margin-bottom: 10px; }
        th, td { border: 1px solid #333; padding: 8px; text-align: center; }
        th { background-color: #eee; }
        tfoot td { font-weight: bold; background-color: #f0f0f0; }
        h2 { margin-top: 30px; }
    </style>
</head>
<body>

<h2>Coincidencias</h2>
@if(count($resultado['coinciden'] ?? []) > 0)
<table>
    <thead>
        <tr>
            <th>Valor Movimiento</th>
            <th>Valor Banco</th>
            <th>Fila Banco</th>
            <th>Fila Movimiento</th>
            <th>Tipo</th>
            <th>Diferencia</th>
        </tr>
    </thead>
    <tbody>
        @foreach($resultado['coinciden'] ?? [] as $item)
        <tr>
            <td>{{ number_format($item['valor_mov'], 2) }}</td>
            <td>{{ number_format($item['valor_banco'], 2) }}</td>
            <td>{{ $item['fila_banco'] }}</td>
            <td>{{ $item['fila_movimiento'] }}</td>
            <td>{{ $item['tipo'] }}</td>
            <td>{{ number_format($item['diferencia'], 2) }}</td>
        </tr>
        @endforeach
    </tbody>
    <tfoot>
        <tr>
            <td colspan="6">Total de registros: {{ count($resultado['coinciden'] ?? []) }}</td>
        </tr>
    </tfoot>
</table>
@else
<p>No hay coincidencias.</p>
@endif

<h2>Solo Banco</h2>
@if(count($resultado['solo_banco'] ?? []) > 0)
<table>
    <thead>
        <tr>
            <th>Valor</th>
            <th>Fila Banco</th>
        </tr>
    </thead>
    <tbody>
        @foreach($resultado['solo_banco'] ?? [] as $item)
        <tr>
            <td>{{ number_format($item['valor'], 2) }}</td>
            <td>{{ $item['fila_banco'] }}</td>
        </tr>
        @endforeach
    </tbody>
    <tfoot>
        <tr>
            <td colspan="2">Total de registros: {{ count($resultado['solo_banco'] ?? []) }}</td>
        </tr>
    </tfoot>
</table>
@else
<p>No hay movimientos solo en Banco.</p>
@endif

<h2>Solo Movimiento</h2>
@if(count($resultado['solo_movimiento'] ?? []) > 0)
<table>
    <thead>
        <tr>
            <th>Valor</th>
            <th>Fila Movimiento</th>
            <th>Tipo</th>
        </tr>
    </thead>
    <tbody>
        @foreach($resultado['solo_movimiento'] ?? [] as $item)
        <tr>
            <td>{{ number_format($item['valor'], 2) }}</td>
            <td>{{ $item['fila_movimiento'] }}</td>
            <td>{{ $item['tipo'] }}</td>
        </tr>
        @endforeach
    </tbody>
    <tfoot>
        <tr>
            <td colspan="3">Total de registros: {{ count($resultado['solo_movimiento'] ?? []) }}</td>
        </tr>
    </tfoot>
</table>
@else
<p>No hay movimientos solo en Movimiento.</p>
@endif

</body>
</html>