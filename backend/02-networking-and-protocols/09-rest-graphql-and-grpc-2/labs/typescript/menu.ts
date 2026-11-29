import { BatchLoader } from "./batch-loader.ts";

type Dish = { id: number; name: string; vendorId: number };
type Vendor = { id: number; name: string };

// A pretend database that counts how many queries it is sent.
export class FakeDb {
  queries = 0;
  dishes: Dish[] = Array.from({ length: 20 }, (_, i) => ({ id: i + 1, name: `dish ${i + 1}`, vendorId: (i % 5) + 1 }));
  vendors: Vendor[] = Array.from({ length: 5 }, (_, i) => ({ id: i + 1, name: `vendor ${i + 1}` }));

  async allDishes(): Promise<Dish[]> { this.queries++; return this.dishes; }
  async vendor(id: number): Promise<Vendor> { this.queries++; return this.vendors.find((v) => v.id === id)!; }
  async vendorsByIds(ids: number[]): Promise<Vendor[]> {
    this.queries++; // SELECT ... WHERE id = ANY($1)
    return ids.map((id) => this.vendors.find((v) => v.id === id)!);
  }
}

// What a GraphQL server does for { dishes { name vendor { name } } } with plain resolvers.
export async function menuNaive(db: FakeDb) {
  const dishes = await db.allDishes();
  return Promise.all(dishes.map(async (d) => ({ name: d.name, vendor: (await db.vendor(d.vendorId)).name })));
}

export async function menuBatched(db: FakeDb) {
  const vendors = new BatchLoader((ids: number[]) => db.vendorsByIds(ids));
  const dishes = await db.allDishes();
  return Promise.all(dishes.map(async (d) => ({ name: d.name, vendor: (await vendors.load(d.vendorId)).name })));
}
