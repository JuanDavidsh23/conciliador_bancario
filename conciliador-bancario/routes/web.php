<?php
use App\Http\Controllers\ConciliacionController;
use Illuminate\Support\Facades\Route;

Route::get('/', function () {
    return view('conciliar');
});

Route::post('/conciliar', [ConciliacionController::class, 'conciliar']);