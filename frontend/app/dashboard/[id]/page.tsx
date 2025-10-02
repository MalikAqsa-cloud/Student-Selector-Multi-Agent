'use client'

import { useState, useEffect } from 'react'
import { useParams } from 'next/navigation'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Progress } from '@/components/ui/progress'
import { Badge } from '@/components/ui/badge'
import { Upload, FileText, Brain, CheckCircle, XCircle } from 'lucide-react'
import { toast } from '@/hooks/use-toast'

interface StudentStatus {
  student_id: number
  status: string
  can_proceed: boolean
}

interface Submission {
  id: number
  video_filename: string
  status: string
  created_at: string
  has_transcript: boolean
  has_summary: boolean
}

export default function StudentDashboard() {
  const params = useParams()
  const studentId = params.id as string
  const [studentStatus, setStudentStatus] = useState<StudentStatus | null>(null)
  const [submissions, setSubmissions] = useState<Submission[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [selectedFile, setSelectedFile] = useState<File | null>(null)

  useEffect(() => {
    fetchStudentStatus()
    fetchSubmissions()
  }, [studentId])

  const fetchStudentStatus = async () => {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/students/${studentId}/status`)
      if (response.ok) {
        const data = await response.json()
        setStudentStatus(data)
      }
    } catch (error) {
      console.error('Error fetching student status:', error)
    }
  }

  const fetchSubmissions = async () => {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/students/${studentId}/submissions`)
      if (response.ok) {
        const data = await response.json()
        setSubmissions(data.submissions)
      }
    } catch (error) {
      console.error('Error fetching submissions:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const handleFileUpload = async () => {
    if (!selectedFile) {
      toast({
        title: "No file selected",
        description: "Please select a video file to upload.",
        variant: "destructive",
      })
      return
    }

    const formData = new FormData()
    formData.append('video', selectedFile)
    formData.append('student_id', studentId)

    try {
      const response = await fetch('http://localhost:8000/api/v1/upload-video', {
        method: 'POST',
        body: formData,
      })

      if (response.ok) {
        const result = await response.json()
        toast({
          title: "Upload Successful",
          description: "Your video has been uploaded successfully.",
        })
        fetchSubmissions()
        setSelectedFile(null)
      } else {
        const error = await response.json()
        toast({
          title: "Upload Failed",
          description: error.detail || "Please try again.",
          variant: "destructive",
        })
      }
    } catch (error) {
      toast({
        title: "Upload Error",
        description: "Network error. Please try again.",
        variant: "destructive",
      })
    }
  }

  const generateTranscript = async (submissionId: number) => {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/generate-transcript/${submissionId}`, {
        method: 'POST',
      })

      if (response.ok) {
        toast({
          title: "Processing Started",
          description: "Transcript generation has started. This may take a few minutes.",
        })
        fetchSubmissions()
      } else {
        const error = await response.json()
        toast({
          title: "Processing Failed",
          description: error.detail || "Please try again.",
          variant: "destructive",
        })
      }
    } catch (error) {
      toast({
        title: "Error",
        description: "Network error. Please try again.",
        variant: "destructive",
      })
    }
  }

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'selected':
        return <Badge className="bg-green-100 text-green-800">Selected</Badge>
      case 'pending':
        return <Badge className="bg-yellow-100 text-yellow-800">Pending</Badge>
      case 'rejected':
        return <Badge className="bg-red-100 text-red-800">Rejected</Badge>
      default:
        return <Badge className="bg-gray-100 text-gray-800">{status}</Badge>
    }
  }

  const getSubmissionStatusBadge = (status: string) => {
    switch (status) {
      case 'completed':
        return <Badge className="bg-green-100 text-green-800">Completed</Badge>
      case 'processing':
        return <Badge className="bg-blue-100 text-blue-800">Processing</Badge>
      case 'failed':
        return <Badge className="bg-red-100 text-red-800">Failed</Badge>
      default:
        return <Badge className="bg-gray-100 text-gray-800">{status}</Badge>
    }
  }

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
    <div className="min-h-screen bg-gray-50 p-4">
      <div className="max-w-6xl mx-auto space-y-6">
        {/* Header */}
        <div className="bg-white rounded-lg shadow p-6">
          <h1 className="text-3xl font-bold text-gray-900">Student Dashboard</h1>
          <p className="text-gray-600 mt-2">Student ID: {studentId}</p>
          
          {studentStatus && (
            <div className="mt-4 flex items-center space-x-4">
              <span className="text-sm font-medium">Status:</span>
              {getStatusBadge(studentStatus.status)}
              {studentStatus.can_proceed && (
                <span className="text-green-600 text-sm font-medium">✓ Ready to proceed</span>
              )}
            </div>
          )}
        </div>

        {/* Video Upload Section */}
        {studentStatus?.can_proceed && (
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <Upload className="h-5 w-5" />
                <span>Upload Video</span>
              </CardTitle>
              <CardDescription>
                Upload your MP4 video file for processing and quiz generation
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <input
                  type="file"
                  accept=".mp4"
                  onChange={(e) => setSelectedFile(e.target.files?.[0] || null)}
                  className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"
                />
              </div>
              <Button 
                onClick={handleFileUpload}
                disabled={!selectedFile}
                className="w-full"
              >
                Upload Video
              </Button>
            </CardContent>
          </Card>
        )}

        {/* Submissions */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <FileText className="h-5 w-5" />
              <span>Your Submissions</span>
            </CardTitle>
            <CardDescription>
              Track your video submissions and their processing status
            </CardDescription>
          </CardHeader>
          <CardContent>
            {submissions.length === 0 ? (
              <div className="text-center py-8 text-gray-500">
                No submissions yet. Upload a video to get started.
              </div>
            ) : (
              <div className="space-y-4">
                {submissions.map((submission) => (
                  <div key={submission.id} className="border rounded-lg p-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <h3 className="font-medium">{submission.video_filename}</h3>
                        <p className="text-sm text-gray-500">
                          Uploaded: {new Date(submission.created_at).toLocaleDateString()}
                        </p>
                      </div>
                      <div className="flex items-center space-x-2">
                        {getSubmissionStatusBadge(submission.status)}
                        {submission.status === 'uploaded' && (
                          <Button
                            size="sm"
                            onClick={() => generateTranscript(submission.id)}
                          >
                            Generate Transcript
                          </Button>
                        )}
                        {submission.has_transcript && (
                          <Button
                            size="sm"
                            variant="outline"
                            onClick={() => window.open(`/submission/${submission.id}`, '_blank')}
                          >
                            View Transcript
                          </Button>
                        )}
                      </div>
                    </div>
                    
                    {/* Progress indicators */}
                    <div className="mt-3 space-y-2">
                      <div className="flex items-center space-x-2 text-sm">
                        {submission.has_transcript ? (
                          <CheckCircle className="h-4 w-4 text-green-500" />
                        ) : (
                          <XCircle className="h-4 w-4 text-gray-400" />
                        )}
                        <span>Transcript Generated</span>
                      </div>
                      <div className="flex items-center space-x-2 text-sm">
                        {submission.has_summary ? (
                          <CheckCircle className="h-4 w-4 text-green-500" />
                        ) : (
                          <XCircle className="h-4 w-4 text-gray-400" />
                        )}
                        <span>Summary Created</span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>

        {/* Instructions */}
        <Card>
          <CardHeader>
            <CardTitle>How it Works</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid md:grid-cols-2 gap-4">
              <div className="space-y-2">
                <h3 className="font-medium">1. Upload Video</h3>
                <p className="text-sm text-gray-600">
                  Upload your MP4 video file. The system will extract audio and generate a transcript.
                </p>
              </div>
              <div className="space-y-2">
                <h3 className="font-medium">2. Review Transcript</h3>
                <p className="text-sm text-gray-600">
                  View the generated transcript and summary to understand the content.
                </p>
              </div>
              <div className="space-y-2">
                <h3 className="font-medium">3. Take Quiz</h3>
                <p className="text-sm text-gray-600">
                  Answer multiple-choice questions based on the video content.
                </p>
              </div>
              <div className="space-y-2">
                <h3 className="font-medium">4. View Results</h3>
                <p className="text-sm text-gray-600">
                  Get instant feedback and see if you passed (70% or higher).
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}


