<?php

namespace App\Http\Controllers;

use Illuminate\Http\Request;
use Illuminate\Support\Facades\File;

class ConciliacionController extends Controller
{
    public function conciliar(Request $request)
    {
        // 1️⃣ Validar archivos
        $request->validate([
            'movimiento' => 'required|file|mimes:xlsx',
            'banco' => 'required|file|mimes:xlsx',
        ]);

        // 2️⃣ Preparar rutas y mover archivos a temp
        $tempDir = storage_path('app/temp');

        // Crear carpeta temp si no existe
        if (!File::exists($tempDir)) {
            File::makeDirectory($tempDir, 0755, true);
        }

        $movimientoFile = $request->file('movimiento');
        $bancoFile = $request->file('banco');

        $movimientoPath = $tempDir . '/' . $movimientoFile->getClientOriginalName();
        $bancoPath = $tempDir . '/' . $bancoFile->getClientOriginalName();

        // Mover archivos
        $movimientoFile->move($tempDir, $movimientoFile->getClientOriginalName());
        $bancoFile->move($tempDir, $bancoFile->getClientOriginalName());

        // 3️⃣ Ruta de Python y script
        $python = base_path('venv/bin/python3');
        $script = base_path('python/conciliar.py');

        // 4️⃣ Comando seguro para exec
        $command = "\"$python\" \"$script\" " . escapeshellarg($movimientoPath) . " " . escapeshellarg($bancoPath) . " 2>&1";

        // 5️⃣ Ejecutar Python
        exec($command, $output, $status);

        // 6️⃣ Unir salida en string
        $outputStr = trim(implode("\n", $output));

        // 7️⃣ Intentar decodificar JSON
        $resultado = json_decode($outputStr, true);

        // 8️⃣ Depurar si JSON falla
        if (is_null($resultado)) {
            return dd([
                'status' => $status,
                'output' => $outputStr,
                'command' => $command,
                'movimiento_path_exists' => File::exists($movimientoPath),
                'banco_path_exists' => File::exists($bancoPath)
            ]);
        }

        // 9️⃣ Asegurar claves
        $resultado['coinciden'] = $resultado['coinciden'] ?? [];
        $resultado['solo_banco'] = $resultado['solo_banco'] ?? [];
        $resultado['solo_movimiento'] = $resultado['solo_movimiento'] ?? [];

        //  🔟 Enviar a vista
        return view('resultado', compact('resultado'));
    }
}