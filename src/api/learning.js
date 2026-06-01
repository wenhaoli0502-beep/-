import apiClient from './client.js'

function mapPoem(p) {
  return {
    ...p,
    imageryItems: p.imagery_items ?? [],
    quizQuestion: p.quiz_question ?? '',
    quizOptions: p.quiz_options ?? [],
    correctAnswer: p.correct_answer ?? '',
  }
}

export const learningApi = {
  async getPoems() {
    const data = await apiClient.get('/api/learning/poems')
    return data.map(mapPoem)
  },

  async getPoem(id) {
    const data = await apiClient.get(`/api/learning/poems/${id}`)
    return mapPoem(data)
  }
}

export default learningApi
