'use client'

import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { useRouter } from 'next/navigation'
import { toast } from '@/hooks/use-toast'
import { 
  Users, 
  Brain, 
  Trophy, 
  Mail, 
  Video, 
  FileText, 
  CheckCircle, 
  Clock,
  TrendingUp
} from 'lucide-react'

interface Student {
  id: number
  name: string
  email: string
  phone: string
  quiz_completed: boolean
  quiz_score: number
  is_selected: boolean
  selection_rank?: number
  video_submitted: boolean
  transcript_generated: boolean
  selection_email_sent: boolean
  interview_email_sent: boolean
  registration_date: string
}

interface QuizTopic {
  id: number
  topic_name: string
  description: string
  created_at: string
  questions_count: number
}

interface LeaderboardEntry {
  rank: number
  student_id: number
  name: string
  email: string
  score: number
  is_selected: boolean
  quiz_completed_at: string
}

export default function AdminDashboard() {
  const router = useRouter()
  const [students, setStudents] = useState<Student[]>([])
  const [topics, setTopics] = useState<QuizTopic[]>([])
  const [leaderboard, setLeaderboard] = useState<LeaderboardEntry[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [activeTab, setActiveTab] = useState('overview')

  // Form states
  const [newTopic, setNewTopic] = useState({ topic_name: '', description: '' })
  const [selectedTopicId, setSelectedTopicId] = useState<number | null>(null)

  useEffect(() => {
    fetchDashboardData()
  }, [])

  const fetchDashboardData = async () => {
    try {
      const [studentsRes, topicsRes, leaderboardRes] = await Promise.all([
        fetch('http://localhost:8000/api/v1/students'),
        fetch('http://localhost:8000/api/v1/quiz-topics'),
        fetch('http://localhost:8000/api/v1/leaderboard')
      ])

      if (studentsRes.ok) {
        const studentsData = await studentsRes.json()
        setStudents(studentsData.students)
      }

      if (topicsRes.ok) {
        const topicsData = await topicsRes.json()
        setTopics(topicsData.topics)
      }

      if (leaderboardRes.ok) {
        const leaderboardData = await leaderboardRes.json()
        setLeaderboard(leaderboardData.leaderboard)
      }
    } catch (error) {
      console.error('Error fetching dashboard data:', error)
      toast({
        title: "Error",
        description: "Failed to load dashboard data",
        variant: "destructive",
      })
    } finally {
      setIsLoading(false)
    }
  }

  const createTopic = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/create-quiz-topic', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(newTopic)
      })

      if (response.ok) {
        toast({
          title: "Success",
          description: "Quiz topic created successfully",
        })
        setNewTopic({ topic_name: '', description: '' })
        fetchDashboardData()
      } else {
        const error = await response.json()
        toast({
          title: "Error",
          description: error.detail || "Failed to create topic",
          variant: "destructive",
        })
      }
    } catch (error) {
      toast({
        title: "Error",
        description: "Network error",
        variant: "destructive",
      })
    }
  }

  const generateQuiz = async (topicId: number) => {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/generate-quiz/${topicId}`, {
        method: 'POST'
      })

      if (response.ok) {
        toast({
          title: "Success",
          description: "Quiz generated successfully",
        })
        fetchDashboardData()
      } else {
        const error = await response.json()
        toast({
          title: "Error",
          description: error.detail || "Failed to generate quiz",
          variant: "destructive",
        })
      }
    } catch (error) {
      toast({
        title: "Error",
        description: "Network error",
        variant: "destructive",
      })
    }
  }

  const runSelection = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/run-selection', {
        method: 'POST'
      })

      if (response.ok) {
        const result = await response.json()
        toast({
          title: "Success",
          description: `Selection completed. ${result.selected_count} students selected.`,
        })
        fetchDashboardData()
      } else {
        const error = await response.json()
        toast({
          title: "Error",
          description: error.detail || "Failed to run selection",
          variant: "destructive",
        })
      }
    } catch (error) {
      toast({
        title: "Error",
        description: "Network error",
        variant: "destructive",
      })
    }
  }

  const getStats = () => {
    const totalStudents = students.length
    const completedQuiz = students.filter(s => s.quiz_completed).length
    const selectedStudents = students.filter(s => s.is_selected).length
    const videoSubmitted = students.filter(s => s.video_submitted).length
    const transcriptGenerated = students.filter(s => s.transcript_generated).length

    return {
      totalStudents,
      completedQuiz,
      selectedStudents,
      videoSubmitted,
      transcriptGenerated,
      completionRate: totalStudents > 0 ? (completedQuiz / totalStudents) * 100 : 0,
      selectionRate: completedQuiz > 0 ? (selectedStudents / completedQuiz) * 100 : 0
    }
  }

  const stats = getStats()

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading dashboard...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-6">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">Admin Dashboard</h1>
              <p className="text-gray-600 mt-1">Intelligent Student Selection & Evaluation Platform</p>
            </div>
            <Button onClick={() => router.push('/')}>
              Student Portal
            </Button>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-6">
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="quiz">Quiz Management</TabsTrigger>
            <TabsTrigger value="students">Students</TabsTrigger>
            <TabsTrigger value="leaderboard">Leaderboard</TabsTrigger>
          </TabsList>

          {/* Overview Tab */}
          <TabsContent value="overview" className="space-y-6">
            {/* Stats Cards */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">Total Students</CardTitle>
                  <Users className="h-4 w-4 text-muted-foreground" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{stats.totalStudents}</div>
                  <p className="text-xs text-muted-foreground">
                    Registered students
                  </p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">Quiz Completed</CardTitle>
                  <Brain className="h-4 w-4 text-muted-foreground" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{stats.completedQuiz}</div>
                  <p className="text-xs text-muted-foreground">
                    {stats.completionRate.toFixed(1)}% completion rate
                  </p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">Selected Students</CardTitle>
                  <Trophy className="h-4 w-4 text-muted-foreground" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{stats.selectedStudents}</div>
                  <p className="text-xs text-muted-foreground">
                    {stats.selectionRate.toFixed(1)}% selection rate
                  </p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">Videos Processed</CardTitle>
                  <Video className="h-4 w-4 text-muted-foreground" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{stats.transcriptGenerated}</div>
                  <p className="text-xs text-muted-foreground">
                    Transcripts generated
                  </p>
                </CardContent>
              </Card>
            </div>

            {/* Quick Actions */}
            <Card>
              <CardHeader>
                <CardTitle>Quick Actions</CardTitle>
                <CardDescription>Manage the selection process</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex flex-wrap gap-4">
                  <Button onClick={runSelection} disabled={stats.completedQuiz === 0}>
                    Run Student Selection
                  </Button>
                  <Button variant="outline" onClick={() => setActiveTab('quiz')}>
                    Manage Quiz Topics
                  </Button>
                  <Button variant="outline" onClick={() => setActiveTab('students')}>
                    View All Students
                  </Button>
                </div>
                
                {stats.completedQuiz > 0 && (
                  <div className="mt-4 p-4 bg-blue-50 rounded-lg">
                    <p className="text-sm text-blue-800">
                      <strong>{stats.completedQuiz}</strong> students have completed the quiz. 
                      You can now run the selection process to choose the top 10%.
                    </p>
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          {/* Quiz Management Tab */}
          <TabsContent value="quiz" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Create New Quiz Topic</CardTitle>
                <CardDescription>Add a new topic for quiz generation</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <Label htmlFor="topic_name">Topic Name</Label>
                    <Input
                      id="topic_name"
                      value={newTopic.topic_name}
                      onChange={(e) => setNewTopic({ ...newTopic, topic_name: e.target.value })}
                      placeholder="e.g., Machine Learning Fundamentals"
                    />
                  </div>
                  <div>
                    <Label htmlFor="description">Description</Label>
                    <Textarea
                      id="description"
                      value={newTopic.description}
                      onChange={(e) => setNewTopic({ ...newTopic, description: e.target.value })}
                      placeholder="Brief description of the topic"
                    />
                  </div>
                </div>
                <Button onClick={createTopic} disabled={!newTopic.topic_name}>
                  Create Topic
                </Button>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Quiz Topics</CardTitle>
                <CardDescription>Manage existing quiz topics</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {topics.map((topic) => (
                    <div key={topic.id} className="flex items-center justify-between p-4 border rounded-lg">
                      <div>
                        <h3 className="font-medium">{topic.topic_name}</h3>
                        <p className="text-sm text-gray-600">{topic.description}</p>
                        <p className="text-xs text-gray-500 mt-1">
                          {topic.questions_count} questions • Created {new Date(topic.created_at).toLocaleDateString()}
                        </p>
                      </div>
                      <div className="flex gap-2">
                        <Button
                          size="sm"
                          onClick={() => generateQuiz(topic.id)}
                          disabled={topic.questions_count > 0}
                        >
                          {topic.questions_count > 0 ? 'Generated' : 'Generate Quiz'}
                        </Button>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Students Tab */}
          <TabsContent value="students" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>All Students</CardTitle>
                <CardDescription>View and manage student records</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {students.map((student) => (
                    <div key={student.id} className="p-4 border rounded-lg">
                      <div className="flex items-center justify-between">
                        <div>
                          <h3 className="font-medium">{student.name}</h3>
                          <p className="text-sm text-gray-600">{student.email}</p>
                          <div className="flex gap-2 mt-2">
                            {student.quiz_completed && (
                              <Badge variant="outline">Quiz: {student.quiz_score}%</Badge>
                            )}
                            {student.is_selected && (
                              <Badge className="bg-green-100 text-green-800">Selected</Badge>
                            )}
                            {student.video_submitted && (
                              <Badge variant="outline">Video Submitted</Badge>
                            )}
                            {student.transcript_generated && (
                              <Badge variant="outline">Transcript Ready</Badge>
                            )}
                          </div>
                        </div>
                        <div className="text-right text-sm text-gray-500">
                          <p>Rank: {student.selection_rank || 'N/A'}</p>
                          <p>Registered: {new Date(student.registration_date).toLocaleDateString()}</p>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Leaderboard Tab */}
          <TabsContent value="leaderboard" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Student Leaderboard</CardTitle>
                <CardDescription>Ranked by quiz performance</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {leaderboard.map((entry) => (
                    <div key={entry.student_id} className="flex items-center justify-between p-4 border rounded-lg">
                      <div className="flex items-center space-x-4">
                        <div className="flex items-center justify-center w-8 h-8 bg-blue-100 text-blue-800 rounded-full font-bold">
                          {entry.rank}
                        </div>
                        <div>
                          <h3 className="font-medium">{entry.name}</h3>
                          <p className="text-sm text-gray-600">{entry.email}</p>
                        </div>
                      </div>
                      <div className="text-right">
                        <div className="text-lg font-bold">{entry.score}%</div>
                        {entry.is_selected && (
                          <Badge className="bg-green-100 text-green-800">Selected</Badge>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  )
}


