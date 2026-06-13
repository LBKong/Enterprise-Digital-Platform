import { createStore } from 'vuex'

export default createStore({
  state: {
    user: { username: '管理员' }
  },
  mutations: {
    setUser(state, user) {
      state.user = user
    }
  },
  getters: {
    currentUser: state => state.user
  }
}) 