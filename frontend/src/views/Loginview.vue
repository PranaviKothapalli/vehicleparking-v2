<template>
  <div class="login-container">
    <h2>Login to Your Account</h2>

    <form @submit.prevent="handleLogin">
      <div class="form-group">
        <label for="email">Email</label>
        <input
          v-model="email"
          type="email"
          id="email"
          required
          placeholder="you@example.com"
        />
      </div>

      <div class="form-group">
        <label for="password">Password</label>
        <input
          v-model="password"
          type="password"
          id="password"
          required
          placeholder="Enter your password"
        />
      </div>

      <button type="submit" class="btn" :disabled="loading">
        {{ loading ? 'Logging in...' : 'Login' }}
      </button>
    </form>

    <p class="register-link">
      Don't have an account?
      <router-link to="/register">Click here to register</router-link>
    </p>
  </div>
</template>

<script>
export default {
  name: 'LoginPage',
  data() {
    return {
      email: '',
      password: '',
      loading: false,
    };
  },
  methods: {
    async handleLogin() {
      this.loading = true;
      try {
        const response = await fetch('http://127.0.0.1:5000/login', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          credentials: 'include',
          body: JSON.stringify({
            email: this.email.trim(),
            password: this.password.trim(),
          }),
        });

        const data = await response.json();

        if (!response.ok) {
          alert(data.msg || 'Login failed. Please try again.');
          this.loading = false;
          return;
        }

        if (!data.token || !data.user) {
          alert('Invalid response from server. Please try again.');
          this.loading = false;
          return;
        }

        localStorage.setItem('token', data.token);
        localStorage.setItem('user_id', data.user.id)

        const role = data.user.role;
        if (role === 'admin') {
          this.$router.push('/admindashboard');
        } else if (role === 'user') {
          this.$router.push('/userdashboard');
        } else {
          alert('Unknown user role.');
        }
      } catch (err) {
        console.error('Login error:', err);
        alert('An error occurred. Please check your network and try again.');
      } finally {
        this.loading = false;
      }
    },
  },
};
</script>

<style scoped>
.login-container {
  max-width: 400px;
  margin: auto;
  padding: 2rem;
  border-radius: 8px;
  background-color: #f9f9f9;
  box-shadow: 0 0 10px rgba(0, 0, 0, 0.1);
}

h2 {
  text-align: center;
  margin-bottom: 1.5rem;
}

.form-group {
  margin-bottom: 1.2rem;
}

label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 500;
}

input {
  width: 100%;
  padding: 0.6rem;
  border: 1px solid #ccc;
  border-radius: 4px;
  font-size: 1rem;
}

.btn {
  width: 100%;
  padding: 0.7rem;
  background-color: #4caf50;
  color: white;
  font-size: 1rem;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.btn:disabled {
  background-color: #a5d6a7;
  cursor: not-allowed;
}

.btn:hover:enabled {
  background-color: #45a049;
}

.register-link {
  text-align: center;
  margin-top: 1rem;
}

.register-link a {
  color: #007bff;
  text-decoration: none;
}

.register-link a:hover {
  text-decoration: underline;
}
</style>
