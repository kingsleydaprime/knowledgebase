import type { Dish, NewDish, DishChanges } from "./menu.types.ts";

const dishes: Dish[] = [
  { id: "1", name: "Jollof rice", priceNaira: 1500, available: true },
  { id: "2", name: "Beans and plantain", priceNaira: 1200, available: true },
  { id: "3", name: "Pounded yam and egusi", priceNaira: 2500, available: false },
];
let nextId = 4;

export const menuRepository = {
  async list(): Promise<Dish[]> {
    return [...dishes];
  },

  async findById(id: string): Promise<Dish | null> {
    return dishes.find((d) => d.id === id) ?? null;
  },

  async create(input: NewDish): Promise<Dish> {
    const dish: Dish = { id: String(nextId++), ...input, available: true };
    dishes.push(dish);
    return dish;
  },

  async update(id: string, changes: DishChanges): Promise<Dish | null> {
    const dish = dishes.find((d) => d.id === id);
    if (!dish) return null;
    Object.assign(dish, changes);
    return dish;
  },

  async remove(id: string): Promise<boolean> {
    const index = dishes.findIndex((d) => d.id === id);
    if (index === -1) return false;
    dishes.splice(index, 1);
    return true;
  },
};
