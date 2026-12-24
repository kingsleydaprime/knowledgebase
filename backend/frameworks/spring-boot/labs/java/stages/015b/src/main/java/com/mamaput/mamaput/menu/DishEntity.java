package com.mamaput.mamaput.menu;

import com.mamaput.mamaput.orders.OrderEntity;
import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.OneToMany;
import jakarta.persistence.Table;
import java.util.ArrayList;
import java.util.List;

@Entity
@Table(name = "dishes")
public class DishEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private String name;

    @Column(name = "price_naira")
    private int priceNaira;

    private boolean available;

    @Column(name = "portions_left")
    private int portionsLeft;

    @OneToMany(mappedBy = "dish", fetch = FetchType.LAZY)
    private List<OrderEntity> orders = new ArrayList<>();

    public DishEntity() {
    }

    public DishEntity(String name, int priceNaira, boolean available, int portionsLeft) {
        this.name = name;
        this.priceNaira = priceNaira;
        this.available = available;
        this.portionsLeft = portionsLeft;
    }

    public Dish toDish() {
        return new Dish(id, name, priceNaira, available, portionsLeft);
    }

    public Long getId() {
        return id;
    }

    public String getName() {
        return name;
    }

    public void setName(String name) {
        this.name = name;
    }

    public int getPriceNaira() {
        return priceNaira;
    }

    public void setPriceNaira(int priceNaira) {
        this.priceNaira = priceNaira;
    }

    public boolean isAvailable() {
        return available;
    }

    public void setAvailable(boolean available) {
        this.available = available;
    }

    public int getPortionsLeft() {
        return portionsLeft;
    }

    public void setPortionsLeft(int portionsLeft) {
        this.portionsLeft = portionsLeft;
    }
}
