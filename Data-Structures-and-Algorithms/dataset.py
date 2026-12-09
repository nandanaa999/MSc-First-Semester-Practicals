from typing import List, Dict, Any


class ClothingItem:
    def __init__(
        self,
        item_id: int,
        name: str,
        category: str,
        gender: str,
        size: str,
        daily_rate: float,
        status: str = "Available"
    ):
        self.item_id = item_id
        self.name = name
        self.category = category
        self.gender = gender
        self.size = size
        self.daily_rate = daily_rate
        self.status = status

    def to_dict(self) -> Dict[str, Any]:
        return {
            "item_id": self.item_id,
            "name": self.name,
            "category": self.category,
            "gender": self.gender,
            "size": self.size,
            "daily_rate": self.daily_rate,
            "status": self.status,
        }

    def __repr__(self) -> str:
        return (
            f"ClothingItem(ID={self.item_id}, "
            f"Name='{self.name}', "
            f"Category='{self.category}', "
            f"Gender='{self.gender}', "
            f"Size='{self.size}', "
            f"Rate=₹{self.daily_rate}/day, "
            f"Status='{self.status}')"
        )

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, ClothingItem):
            return self.item_id == other.item_id
        return False

    def __hash__(self) -> int:
        return hash(self.item_id)


def get_sample_clothing_items() -> List[ClothingItem]:
    return [

        ClothingItem(101, "Classic Black Tuxedo", "Formal", "Male", "L", 2500, "Available"),
        ClothingItem(102, "Embroidered Silk Saree", "Ethnic", "Female", "M", 2800, "Available"),
        ClothingItem(103, "Three Piece Navy Suit", "Formal", "Male", "L", 2200, "Rented"),
        ClothingItem(104, "Designer Wedding Sherwani", "Ethnic", "Male", "XL", 5500, "Available"),
        ClothingItem(105, "Embroidered Anarkali Suit", "Ethnic", "Female", "M", 3200, "Available"),
        ClothingItem(106, "Tailored Charcoal Suit", "Formal", "Male", "L", 2000, "Maintenance"),
        ClothingItem(107, "Bridal Lehenga Choli", "Ethnic", "Female", "L", 6500, "Available"),
        ClothingItem(108, "Classic Black Blazer", "Formal", "Male", "M", 1500, "Available"),
        ClothingItem(109, "Jodhpuri Bandhgala Suit", "Ethnic", "Male", "L", 3500, "Available"),
        ClothingItem(110, "Designer Evening Saree", "Ethnic", "Female", "M", 3000, "Rented"),

        ClothingItem(111, "Double Breasted Formal Suit", "Formal", "Male", "XL", 2800, "Available"),
        ClothingItem(112, "Heavy Embroidered Lehenga", "Ethnic", "Female", "L", 7500, "Available"),
        ClothingItem(113, "Formal Waistcoat Set", "Formal", "Male", "M", 1800, "Available"),
        ClothingItem(114, "Silk Anarkali Gown", "Ethnic", "Female", "M", 3800, "Rented"),
        ClothingItem(115, "Premium Tuxedo Suit", "Formal", "Male", "L", 3500, "Available"),
        ClothingItem(116, "Traditional Kurta Pajama", "Ethnic", "Male", "L", 1800, "Available"),
        ClothingItem(117, "Designer Reception Lehenga", "Ethnic", "Female", "M", 8500, "Available"),
        ClothingItem(118, "Formal Grey Blazer", "Formal", "Male", "L", 1600, "Maintenance"),
        ClothingItem(119, "Embroidered Sharara Set", "Ethnic", "Female", "L", 4000, "Available"),
        ClothingItem(120, "Premium Three Piece Suit", "Formal", "Male", "XL", 3000, "Rented"),

        ClothingItem(121, "Kanjeevaram Silk Saree", "Ethnic", "Female", "M", 4500, "Available"),
        ClothingItem(122, "Formal Black Blazer Set", "Formal", "Male", "L", 2200, "Available"),
        ClothingItem(123, "Velvet Bridal Lehenga", "Ethnic", "Female", "L", 9000, "Available"),
        ClothingItem(124, "Classic Navy Formal Suit", "Formal", "Male", "M", 2300, "Available"),
        ClothingItem(125, "Pathani Suit Set", "Ethnic", "Male", "XL", 2200, "Rented"),
        ClothingItem(126, "Designer Silk Saree", "Ethnic", "Female", "M", 3500, "Available"),
        ClothingItem(127, "Wedding Reception Tuxedo", "Formal", "Male", "L", 3200, "Available"),
        ClothingItem(128, "Zari Work Lehenga", "Ethnic", "Female", "L", 6000, "Available"),
        ClothingItem(129, "Formal Blazer and Trouser Set", "Formal", "Male", "M", 2100, "Rented"),
        ClothingItem(130, "Embroidered Sherwani", "Ethnic", "Male", "XL", 4800, "Maintenance"),

        ClothingItem(131, "Premium Black Tuxedo", "Formal", "Male", "L", 4000, "Available"),
        ClothingItem(132, "Designer Anarkali Dress", "Ethnic", "Female", "M", 4200, "Available"),
        ClothingItem(133, "Formal Three Piece Suit", "Formal", "Male", "L", 2800, "Rented"),
        ClothingItem(134, "Bridal Silk Saree", "Ethnic", "Female", "L", 5500, "Available"),
        ClothingItem(135, "Classic Formal Blazer", "Formal", "Male", "M", 1400, "Available"),
        ClothingItem(136, "Indo Western Sherwani", "Ethnic", "Male", "L", 4500, "Available"),
        ClothingItem(137, "Sequined Reception Saree", "Ethnic", "Female", "M", 3200, "Rented"),
        ClothingItem(138, "Premium Charcoal Suit", "Formal", "Male", "XL", 2600, "Available"),
        ClothingItem(139, "Designer Chaniya Choli", "Ethnic", "Female", "L", 4000, "Available"),
        ClothingItem(140, "Bandhgala Wedding Suit", "Ethnic", "Male", "XL", 5000, "Maintenance"),

        ClothingItem(141, "Formal Black Dinner Suit", "Formal", "Male", "L", 2700, "Available"),
        ClothingItem(142, "Embroidered Wedding Saree", "Ethnic", "Female", "M", 3800, "Available"),
        ClothingItem(143, "Luxury Bridal Lehenga", "Ethnic", "Female", "L", 12000, "Rented"),
        ClothingItem(144, "Classic Formal Waistcoat", "Formal", "Male", "M", 1300, "Available"),
        ClothingItem(145, "Silk Kurta with Jacket", "Ethnic", "Male", "L", 2500, "Available"),
        ClothingItem(146, "Heavy Zari Lehenga", "Ethnic", "Female", "XL", 7000, "Available"),
        ClothingItem(147, "Designer Tuxedo", "Formal", "Male", "L", 4500, "Rented"),
        ClothingItem(148, "Premium Reception Gown", "Ethnic", "Female", "M", 5500, "Available"),
        ClothingItem(149, "Formal Wedding Suit", "Formal", "Male", "XL", 3000, "Available"),
        ClothingItem(150, "Royal Blue Sherwani", "Ethnic", "Male", "L", 6000, "Available")

    ]
