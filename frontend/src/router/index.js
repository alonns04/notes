import { createRouter, createWebHistory } from "vue-router"

import DashboardView from "../components/DashboardView.vue"
import Login from "../components/Login.vue"

const routes = [
  {
    path: "/dashboard",
    name: "dashboard",
    component: DashboardView,
  },
  {
    path: "/login",
    name: "login",
    component: Login,
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
