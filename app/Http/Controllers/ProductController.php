<?php

namespace App\Http\Controllers;

class ProductController extends Controller
{
    private $products;

    public function __construct()
    {
        $this->products = require resource_path('data/products.php');
    }

    // Trang chi tiết sản phẩm
    public function show($id)
    {
        if (!isset($this->products[$id])) {
            abort(404);
        }

        return view('product_detail', [
            'product' => $this->products[$id],
            'id' => $id
        ]);
    }
}
