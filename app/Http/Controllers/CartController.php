<?php

namespace App\Http\Controllers;

use Illuminate\Http\Request;

class CartController extends Controller
{
    public function index()
    {
        $cart = session()->get('cart', []);
        return view('cart', compact('cart'));
    }

public function add($id)
{


    if (!session()->has('user')) {
        return redirect('/login')
            ->with('error', 'Bạn cần đăng nhập để mua hàng');
    }

    $products = require resource_path('data/products.php');

    if (!isset($products[$id])) {
        return back()->with('error', 'Sản phẩm không tồn tại');
    }

    $product = $products[$id];
    $cart = session()->get('cart', []);

    if (isset($cart[$id])) {
        $cart[$id]['quantity']++;
    } else {
        $cart[$id] = [
            'name'     => $product['name'],
            'price'    => $product['price'],
            'image'    => $product['image'],
            'quantity' => 1
        ];
    }

    session()->put('cart', $cart);

    // ⭐ DÒNG QUAN TRỌNG
    return back()->with('success', 'Đã thêm vào giỏ hàng');

}

    public function increase($id)
    {
        $cart = session()->get('cart', []);

        if (isset($cart[$id])) {
            $cart[$id]['quantity']++;
            session()->put('cart', $cart);
        }

        return back();
    }

    public function decrease($id)
    {
        $cart = session()->get('cart', []);

        if (isset($cart[$id]) && $cart[$id]['quantity'] > 1) {
            $cart[$id]['quantity']--;
            session()->put('cart', $cart);
        }

        return back();
    }

    public function remove($id)
    {
        $cart = session()->get('cart', []);

        if (isset($cart[$id])) {
            unset($cart[$id]);
            session()->put('cart', $cart);
        }

        return back();
    }

    public function clear()
    {
        session()->forget('cart');
        return back();
    }
}
