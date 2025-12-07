import streamlit as st
import random
import math
import json
import matplotlib.pyplot as plt

# -----------------------------
# قراءة بيانات المدن
# -----------------------------
with open("cities.json", "r") as f:
    CITIES = json.load(f)

CITY_NAMES = list(CITIES.keys())

POPULATION_SIZE = 20
GENERATIONS = 30
MUTATION_RATE = 0.2

# -----------------------------
# حساب المسافة بين مدينتين
# -----------------------------
def calculate_distance(c1, c2):
    x1, y1 = CITIES[c1]
    x2, y2 = CITIES[c2]
    return math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)

# -----------------------------
# حساب اللياقة
# -----------------------------
def calculate_fitness(path):
    total = 0
    for i in range(len(path) - 1):
        total += calculate_distance(path[i], path[i+1])
    total += calculate_distance(path[-1], path[0])
    return 1 / total, total

# -----------------------------
# Crossover
# -----------------------------
def crossover(p1, p2):
    mid = random.randint(1, len(p1) - 1)
    child = p1[:mid]
    for c in p2:
        if c not in child:
            child.append(c)
    return child

# -----------------------------
# Mutation
# -----------------------------
def mutate(path):
    if random.random() < MUTATION_RATE:
        i1, i2 = random.sample(range(len(path)), 2)
        path[i1], path[i2] = path[i2], path[i1]
    return path

# -----------------------------
# Streamlit APP
# -----------------------------
st.title("Genetic Algorithm – TSP Solver")
st.write("Visualization of the Traveling Salesman Problem using GA")

if st.button("Run Algorithm"):
    # population
    population = []
    for _ in range(POPULATION_SIZE):
        p = CITY_NAMES[:]
        random.shuffle(p)
        population.append(p)

    best_path = None
    best_distance = float("inf")
    distances_over_time = []

    for gen in range(GENERATIONS):

        ranked = []
        for path in population:
            fit, dist = calculate_fitness(path)
            ranked.append({"path": path, "fitness": fit, "distance": dist})

        ranked.sort(key=lambda x: x["fitness"], reverse=True)

        if ranked[0]["distance"] < best_distance:
            best_distance = ranked[0]["distance"]
            best_path = ranked[0]["path"]

        distances_over_time.append(best_distance)

        parents = [x["path"] for x in ranked[:POPULATION_SIZE // 2]]

        next_pop = []
        while len(next_pop) < POPULATION_SIZE:
            p1 = random.choice(parents)
            p2 = random.choice(parents)
            child = crossover(p1, p2)
            child = mutate(child)
            next_pop.append(child)

        population = next_pop

    st.success(f"Best Distance: {best_distance:.2f}")
    st.write("Best Path:", best_path)

    # رسم المسار
    x = [CITIES[c][0] for c in best_path] + [CITIES[best_path[0]][0]]
    y = [CITIES[c][1] for c in best_path] + [CITIES[best_path[0]][1]]

    fig, ax = plt.subplots()
    ax.plot(x, y, marker='o')
    st.pyplot(fig)

    # رسم التحسن عبر الأجيال
    fig2, ax2 = plt.subplots()
    ax2.plot(distances_over_time)
    ax2.set_title("Distance Over Generations")
    st.pyplot(fig2)
