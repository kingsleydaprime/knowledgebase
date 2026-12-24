package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.menu.DishEntity;
import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;
import java.time.OffsetDateTime;
import org.hibernate.annotations.Generated;

@Entity
@Table(name = "orders")
public class OrderEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "dish_id")
    private DishEntity dish;

    private int quantity;

    @Column(name = "total_naira")
    private int totalNaira;

    private String status;

    @Generated
    @Column(name = "created_at", insertable = false, updatable = false)
    private OffsetDateTime createdAt;

    public OrderEntity() {
    }

    public OrderEntity(DishEntity dish, int quantity, int totalNaira) {
        this.dish = dish;
        this.quantity = quantity;
        this.totalNaira = totalNaira;
        this.status = "pending";
    }

    public Order toOrder() {
        return new Order(id, dish.getId(), quantity, totalNaira, status, createdAt);
    }

    public Long getId() {
        return id;
    }

    public DishEntity getDish() {
        return dish;
    }

    public void setStatus(String status) {
        this.status = status;
    }
}
