@extends('layouts.app')

@section('content')

@php
    $products = require resource_path('data/products.php');
@endphp

<h2 class="mb-4 fw-bold">iPhone bán chạy</h2>

<div class="row">
@foreach($products as $id => $product)
    <div class="col-md-3 mb-4">
        <div class="card product-card h-100 text-center">

            <img src="{{ asset('images/products/' . $product['image']) }}"
                 class="card-img-top p-3"
                 alt="{{ $product['name'] }}">

            <div class="card-body">
                <h6 class="fw-bold">{{ $product['name'] }}</h6>

                <p class="text-danger fw-bold">
                    {{ number_format($product['price'], 0, ',', '.') }} VND
                </p>
            </div>
            
            <a href="{{ route('product.show', $id) }}"
               class="btn btn-primary w-100">
                Xem chi tiết
            </a>

        </div>
    </div>
@endforeach
</div>

@endsection
