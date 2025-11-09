from sqlalchemy.orm import sessionmaker
from .powerbi_models import Report, ReportPage, get_engine
from datetime import datetime

class PowerBIDB:
    def __init__(self):
        self.engine = get_engine()
        Session = sessionmaker(bind=self.engine)
        self.session = Session()
    
    def save_report(self, report_id, user_id, environment, instance, data):
        report = self.session.query(Report).filter_by(id=report_id).first()
        if report:
            report.data = data
            report.updated_at = datetime.utcnow()
        else:
            report = Report(
                id=report_id,
                user_id=user_id,
                environment=environment,
                instance=instance,
                data=data
            )
            self.session.add(report)
        self.session.commit()
        return report
    
    def get_report(self, report_id):
        return self.session.query(Report).filter_by(id=report_id).first()
    
    def save_report_pages(self, report_id, user_id, pages_data):
        for page_data in pages_data.get('value', []):
            page_id = page_data.get('name')
            page = self.session.query(ReportPage).filter_by(id=page_id, report_id=report_id).first()
            if page:
                page.data = page_data
                page.updated_at = datetime.utcnow()
            else:
                page = ReportPage(
                    id=page_id,
                    report_id=report_id,
                    user_id=user_id,
                    data=page_data
                )
                self.session.add(page)
        self.session.commit()
    
    def get_report_pages(self, report_id):
        return self.session.query(ReportPage).filter_by(report_id=report_id).all()
    
    def close(self):
        self.session.close()
