<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <title>{{ $product['name'] }} - TaoTotShop</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">

    <style>
        .spec-table th {
            width: 35%;
            background-color: #f5f5f5;
            font-weight: 500;
        }
        .spec-table td {
            background-color: #fff;
        }
    </style>
</head>
<body>

@extends('layouts.app')

@section('content')
<div class="row my-5">
    <div class="col-md-5 text-center">
        <img src="{{ asset('images/products/' . $product['image']) }}"
             class="img-fluid rounded shadow">
    </div>

    <div class="col-md-7">
        <h2 class="fw-bold">{{ $product['name'] }}</h2>

        <h4 class="text-danger my-2">
            {{ number_format($product['price'], 0, ',', '.') }} VND
        </h4>

        <p class="text-muted">
            {{ $product['description'] ?? '' }}
        </p>

        @if(isset($product['specs']))
            <h5 class="fw-bold mt-4 mb-3">Thông số kỹ thuật</h5>
            <table class="table table-bordered">
                @foreach($product['specs'] as $key => $value)
                    <tr>
                        <th style="width:35%">{{ $key }}</th>
                        <td>{{ $value }}</td>
                    </tr>
                @endforeach
            </table>
        @endif

        @if(session('user'))
            <form method="POST" action="{{ route('cart.add', $id) }}">
                @csrf
                <button type="submit" class="btn btn-primary btn-lg w-100">
                    🛒 Thêm vào giỏ hàng
                </button>
            </form>
        @else
            <div class="alert alert-warning mt-3">
                Vui lòng <a href="{{ route('login') }}">đăng nhập</a> để mua hàng
            </div>
        @endif
    </div>
</div>
@endsection

@include('layouts.footer')
</body>
</html>
