@extends('layouts.app')

@section('content')
<div class="container mt-5">
    <h2 class="mb-4">🛒 Giỏ hàng của bạn</h2>

    @if(empty($cart))
        <p>Giỏ hàng đang trống.</p>
    @else
        <table class="table align-middle">
            <thead>
                <tr>
                    <th>Sản phẩm</th>
                    <th>Giá</th>
                    <th class="text-center">Số lượng</th>
                    <th>Thành tiền</th>
                    <th></th>
                </tr>
            </thead>
            <tbody>
                @php $total = 0; @endphp

                @foreach($cart as $id => $item)
                    @php
                        $subtotal = $item['price'] * $item['quantity'];
                        $total += $subtotal;
                    @endphp
                    <tr>
                        <td>
                            <img src="{{ asset('images/products/' . $item['image']) }}"
                                 width="60" class="me-2">
                            {{ $item['name'] }}
                        </td>

                        <td>{{ number_format($item['price'], 0, ',', '.') }} VND</td>

                        <td class="text-center">
                            <div class="d-flex justify-content-center align-items-center gap-2">
                                <form action="{{ route('cart.decrease', $id) }}" method="POST">
                                    @csrf
                                    <button class="btn btn-sm btn-outline-secondary">−</button>
                                </form>

                                <span class="fw-bold">{{ $item['quantity'] }}</span>

                                <form action="{{ route('cart.increase', $id) }}" method="POST">
                                    @csrf
                                    <button class="btn btn-sm btn-outline-secondary">+</button>
                                </form>
                            </div>
                        </td>

                        <td>{{ number_format($subtotal, 0, ',', '.') }} VND</td>

                        <td>
                            <form action="{{ route('cart.remove', $id) }}" method="POST">
                                @csrf
                                <button class="btn btn-sm btn-danger">Xóa</button>
                            </form>
                        </td>
                    </tr>
                @endforeach
            </tbody>
        </table>

        <h4 class="text-end">
            Tổng tiền:
            <span class="text-danger">
                {{ number_format($total, 0, ',', '.') }} VND
            </span>
        </h4>

        <div class="text-end mt-3">
            <a href="{{ route('checkout') }}" class="btn btn-primary">
                💳 Tiến hành thanh toán
            </a>
        </div>
    @endif
</div>
@endsection
