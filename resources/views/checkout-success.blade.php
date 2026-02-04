@extends('layouts.app')

@section('content')
<div class="text-center mt-5">
    <h2 class="text-success">🎉 Đặt hàng thành công!</h2>
    <p>Cảm ơn bạn đã mua hàng tại TaoTotShop</p>

    <a href="{{ route('home') }}" class="btn btn-primary">
        Quay về trang chủ
    </a>
</div>
@endsection
