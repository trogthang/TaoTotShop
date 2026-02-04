<?php

namespace Database\Seeders;

use Illuminate\Database\Seeder;
use Illuminate\Support\Facades\DB;
use Carbon\Carbon;

class OrderSeeder extends Seeder
{
    public function run()
    {
        // ===== 1. DANH SÁCH SẢN PHẨM (LẤY TỪ CODE CỦA BẠN) =====
        $products = [
            1 => ['name' => 'iPhone 14', 'price' => 10360000],
            2 => ['name' => 'iPhone 14 Pro', 'price' => 12990000],
            3 => ['name' => 'iPhone 14 Pro Max', 'price' => 15290000],
            4 => ['name' => 'iPhone 15', 'price' => 16290000],
            5 => ['name' => 'iPhone 15 Pro', 'price' => 21360000],
            6 => ['name' => 'iPhone 15 Pro Max', 'price' => 27490000],
            7 => ['name' => 'iPhone 16', 'price' => 22690000],
            8 => ['name' => 'iPhone 16 Pro', 'price' => 25490000],
            9 => ['name' => 'iPhone 16 Pro Max', 'price' => 29990000],
            10 => ['name' => 'iPhone 17', 'price' => 24490000],
            11 => ['name' => 'iPhone 17 Pro', 'price' => 33790000],
            12 => ['name' => 'iPhone 17 Pro Max', 'price' => 36890000],
        ];

        // ===== 2. DANH SÁCH KHÁCH HÀNG MUA NHIỀU =====
        $customers = [
            ['name' => 'Nguyen Van An', 'email' => 'an@gmail.com'],
            ['name' => 'Tran Thi Binh', 'email' => 'binh@gmail.com'],
            ['name' => 'Le Minh Cuong', 'email' => 'cuong@gmail.com'],
            ['name' => 'Pham Hoai Duc', 'email' => 'duc@gmail.com'],
            ['name' => 'Vo Thanh Hieu', 'email' => 'hieu@gmail.com'],
            ['name' => 'Dang Ngoc Khanh', 'email' => 'khanh@gmail.com'],
            ['name' => 'Hoang Gia Long', 'email' => 'long@gmail.com'],
            ['name' => 'Do Quoc Minh', 'email' => 'minh@gmail.com'],
            ['name' => 'Bui Thanh Nam', 'email' => 'nam@gmail.com'],
            ['name' => 'Nguyen Thu Trang', 'email' => 'trang@gmail.com'],
            ['name' => 'Pham Tuan Vu', 'email' => 'vu@gmail.com'],
            ['name' => 'Truong Van Tung', 'email' => 'tung@gmail.com'],
            ['name' => 'Le Thi Yen', 'email' => 'yen@gmail.com'],
            ['name' => 'Nguyen Quoc Huy', 'email' => 'huy@gmail.com'],
            ['name' => 'Dang Phuong Linh', 'email' => 'linh@gmail.com'],
            ['name' => 'Tran Minh Quan', 'email' => 'quan@gmail.com'],
            ['name' => 'Pham Ngoc Son', 'email' => 'son@gmail.com'],
            ['name' => 'Hoang Thi Thao', 'email' => 'thao@gmail.com'],
            ['name' => 'Do Thanh Trung', 'email' => 'trung@gmail.com'],
            ['name' => 'Nguyen Minh Tuan', 'email' => 'tuan@gmail.com'],
        ];

        // ===== 3. TẠO 300 ĐƠN HÀNG TRONG 6 THÁNG =====
        for ($i = 0; $i < 300; $i++) {

            DB::beginTransaction();

            // random ngày trong 6 tháng gần nhất
            $createdAt = Carbon::now()->subDays(rand(0, 180));

            // random khách hàng (có lặp)
            $customer = $customers[array_rand($customers)];

            // tạo order
            $orderId = DB::table('orders')->insertGetId([
                'customer_name' => $customer['name'],
                'email' => $customer['email'],
                'address' => 'Việt Nam',
                'total_price' => 0,
                'created_at' => $createdAt,
                'updated_at' => $createdAt,
            ]);

            $totalPrice = 0;

            // mỗi đơn 1–3 sản phẩm
            $itemCount = rand(1, 3);

            $productKeys = array_rand($products, $itemCount);
            if (!is_array($productKeys)) {
                $productKeys = [$productKeys];
            }

            foreach ($productKeys as $productId) {
                $quantity = rand(1, 3);
                $price = $products[$productId]['price'];

                DB::table('order_items')->insert([
                    'order_id' => $orderId,
                    'product_id' => $productId,
                    'quantity' => $quantity,
                    'price' => $price,
                    'created_at' => $createdAt,
                    'updated_at' => $createdAt,
                ]);

                $totalPrice += $quantity * $price;
            }

            // cập nhật tổng tiền
            DB::table('orders')
                ->where('id', $orderId)
                ->update(['total_price' => $totalPrice]);

            DB::commit();
        }
    }
}
