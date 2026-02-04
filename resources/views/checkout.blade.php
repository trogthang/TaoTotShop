@extends('layouts.app')

@section('content')
<h3 class="fw-bold mb-4">🧾 Thanh toán</h3>

<form action="{{ route('order.place') }}" method="POST">
    @csrf

    <div class="row">
        <!-- THÔNG TIN KHÁCH HÀNG -->
        <div class="col-md-6">
            <div class="card mb-4">
                <div class="card-header fw-bold">
                    Thông tin khách hàng
                </div>
                <div class="card-body">

                    {{-- Hiển thị --}}
                    <div class="mb-3">
                        <label class="form-label">Họ tên</label>
                        <input type="text" class="form-control"
                               value="{{ session('user')->name ?? '' }}" disabled>
                    </div>

                    {{-- GỬI DỮ LIỆU --}}
                    <input type="hidden" name="name"
                           value="{{ session('user')->name ?? '' }}">

                    <div class="mb-3">
                        <label class="form-label">Email</label>
                        <input type="email" class="form-control"
                               value="{{ session('user')->email ?? '' }}" disabled>
                    </div>

                    <input type="hidden" name="email"
                           value="{{ session('user')->email ?? '' }}">

                    <div class="mb-3">
                        <label class="form-label">Địa chỉ giao hàng</label>
                        <textarea class="form-control" name="address" rows="3"
                                  placeholder="Nhập địa chỉ nhận hàng" required></textarea>
                    </div>

                </div>
            </div>
        </div>

        <!-- ĐƠN HÀNG -->
        <div class="col-md-6">
            <div class="card">
                <div class="card-header fw-bold">
                    Đơn hàng của bạn
                </div>
                <div class="card-body">
                    @php $total = 0; @endphp

                    <table class="table">
                        <thead>
                        <tr>
                            <th>Sản phẩm</th>
                            <th>SL</th>
                            <th>Giá</th>
                        </tr>
                        </thead>
                        <tbody>
                        @foreach($cart as $item)
                            @php
                                $subtotal = $item['price'] * $item['quantity'];
                                $total += $subtotal;
                            @endphp
                            <tr>
                                <td>{{ $item['name'] }}</td>
                                <td>{{ $item['quantity'] }}</td>
                                <td>{{ number_format($subtotal, 0, ',', '.') }} VND</td>
                            </tr>
                        @endforeach
                        </tbody>
                    </table>

                    <hr>

                    <h5 class="text-end fw-bold">
                        Tổng tiền:
                        <span class="text-danger">
                            {{ number_format($total, 0, ',', '.') }} VND
                        </span>
                    </h5>

                    <button type="submit" class="btn btn-success w-100 mt-3">
                        ✅ Xác nhận đặt hàng
                    </button>

                </div>
            </div>
        </div>
    </div>
</form>
@endsection
