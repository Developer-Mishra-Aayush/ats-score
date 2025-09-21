from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from .serializer import JobDescriptionSerializer,JobDescription,ResumeSeriaalizer
from .models import Resume,JobDescription
from .analyzer import process_resume
from django.contrib.auth.decorators import login_required
from accounts.decorators import userprofile_login_required
# Create your views here.

@userprofile_login_required
def resume_upload_view(request):
    context = {'jobs': JobDescription.objects.all()}

    if request.method == 'POST':
        resume = request.FILES.get('resume')
        job_id = request.POST.get('job_description')

        if resume and job_id:
            from .models import Resume
            resume_obj = Resume.objects.create(resume=resume)
            job_desc = JobDescription.objects.get(id=job_id)
            result = process_resume(resume_obj.resume.path, job_desc.job_description)
            context['result'] = result

    return render(request, 'upload.html', context)

class JobDescriptionAPI(APIView):
    def get(self,request):
        queryset = JobDescription.objects.all()
        serializer = JobDescriptionSerializer(queryset,many=True)
        return Response({
            'status' : True,
            'data' : serializer.data,
        })
    

class AnalyzeResumeAPI(APIView):
    def post(self,request):
        try:
            data = request.data
            if not data.get('job_description'):
                return Response({
                    'status':False,
                    'message':'job_description is required',
                    'data':{}
                })
        
        
            serializer = ResumeSeriaalizer(data=data)
            if not serializer.is_valid():
                return Response({
                    'status':False,
                        'message':'erros',
                        'data':serializer.errors
                })
            serializer.save()
            _data = serializer.data
            resume_instance = Resume.objects.get(id = _data['id'])
            resume_path = resume_instance.resume.path
            data = process_resume(resume_path,JobDescription.objects.get(id = data.get('job_description')).job_description)
            print(resume_path)
            return Response({
                    'status':True,
                        'message':'Resume Analyzed',
                        'data':{}
                })
        except Exception as e:
                return Response({
                     'data':False
                })