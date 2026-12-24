package com.mamaput.mamaput.menu;

import org.springframework.data.jpa.repository.JpaRepository;

public interface JpaDishRepository extends JpaRepository<DishEntity, Long> {
}
