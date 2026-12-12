import { menuRepository } from "./menu.repository.ts";
import type { NewDish, DishChanges } from "./menu.types.ts";

export const menuService = {
  async list(onlyAvailable: boolean) {
    const dishes = await menuRepository.list();
    return onlyAvailable ? dishes.filter((d) => d.available) : dishes;
  },

  get(id: string) {
    return menuRepository.findById(id);
  },

  add(input: NewDish) {
    return menuRepository.create(input);
  },

  change(id: string, changes: DishChanges) {
    return menuRepository.update(id, changes);
  },

  remove(id: string) {
    return menuRepository.remove(id);
  },
};
