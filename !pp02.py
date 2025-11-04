class DocumentValidator:
    """
    Класс автоматической валидации входящих документов
    """
    
    def __init__(self):
        self.required_fields = ['number', 'date', 'amount', 'sender_inn', 'receiver_inn']
        self.supported_formats = ['.pdf', '.xml', '.sig', '.p7s']
    
    def validate_document(self, document_data):
        """
        Основной метод валидации документа
        """
        validation_result = {
            'is_valid': True,
            'errors': [],
            'warnings': []
        }
        
        # 1. Проверка целостности файла
        if not self._check_file_integrity(document_data['file_path']):
            validation_result['is_valid'] = False
            validation_result['errors'].append('Файл поврежден или не читается')
        
        # 2. Проверка формата
        if not self._validate_format(document_data['file_format']):
            validation_result['is_valid'] = False
            validation_result['errors'].append(f'Неподдерживаемый формат: {document_data["file_format"]}')
        
        # 3. Проверка обязательных полей
        missing_fields = self._check_required_fields(document_data['fields'])
        if missing_fields:
            validation_result['is_valid'] = False
            validation_result['errors'].append(f'Отсутствуют обязательные поля: {missing_fields}')
        
        # 4. Валидация электронной подписи
        signature_status = self._validate_signature(document_data['signature'])
        if not signature_status['is_valid']:
            validation_result['is_valid'] = False
            validation_result['errors'].append(f'Ошибка подписи: {signature_status["error"]}')
        
        # 5. Проверка ИНН контрагента
        inn_status = self._validate_inn(document_data['sender_inn'])
        if not inn_status['is_valid']:
            validation_result['warnings'].append(f'Проверьте ИНН контрагента: {inn_status["message"]}')
        
        # 6. Проверка на дубликат
        if self._check_duplicate(document_data):
            validation_result['warnings'].append('Возможный дубликат документа')
        
        return validation_result
    
    def _check_file_integrity(self, file_path):
        """Проверка целостности файла"""
        try:
            with open(file_path, 'rb') as file:
                file.read()
            return True
        except Exception:
            return False
    
    def _validate_format(self, file_format):
        """Проверка поддерживаемого формата"""
        return file_format.lower() in self.supported_formats
    
    def _check_required_fields(self, fields):
        """Проверка обязательных полей"""
        return [field for field in self.required_fields if field not in fields]
    
    def _validate_signature(self, signature_data):
        """Валидация электронной подписи"""
        try:
            crypto_provider = CryptoProvider()
            return crypto_provider.verify_signature(signature_data)
        except Exception as err:
            return {'is_valid': False, 'error': str(err)}
    
    def _validate_inn(self, inn):
        """Проверка валидности ИНН"""
        if len(inn) not in [10, 12]:
            return {'is_valid': False, 'message': 'Неверная длина ИНН'}
        
        if not self._verify_inn_checksum(inn):
            return {'is_valid': False, 'message': 'Неверная контрольная сумма ИНН'}
        
        return {'is_valid': True, 'message': 'ИНН корректен'}
    
    def _verify_inn_checksum(self, inn):
        """Проверка контрольной суммы ИНН"""
        try:
            if len(inn) == 10:
                coefficients = [2, 4, 10, 3, 5, 9, 4, 6, 8]
                check_sum = sum(int(inn[i]) * coefficients[i] for i in range(9)) % 11 % 10
                return check_sum == int(inn[9])
            if len(inn) == 12:
                coefficients1 = [7, 2, 4, 10, 3, 5, 9, 4, 6, 8]
                coefficients2 = [3, 7, 2, 4, 10, 3, 5, 9, 4, 6, 8]
                check_sum1 = sum(int(inn[i]) * coefficients1[i] for i in range(10)) % 11 % 10
                check_sum2 = sum(int(inn[i]) * coefficients2[i] for i in range(11)) % 11 % 10
                return check_sum1 == int(inn[10]) and check_sum2 == int(inn[11])
        except (ValueError, IndexError):
            return False
        return False
    
    def _check_duplicate(self, document_data):
        """Проверка на дубликат"""
        database = DocumentDatabase()
        return database.find_similar_documents(
            document_data['number'],
            document_data['date'],
            document_data['amount']
        )


class CryptoProvider:
    """
    Класс для работы с криптографическими операциями
    """
    
    def verify_signature(self, signature_data):
        """Проверка электронной подписи"""
        try:
            cert_status = self._check_certificate()
            signature_valid = self._verify_crypto_signature()
            
            return {
                'is_valid': cert_status and signature_valid,
                'timestamp': signature_data.get('timestamp'),
                'certificate_owner': signature_data.get('owner')
            }
        except Exception as err:
            return {'is_valid': False, 'error': str(err)}
    
    def _check_certificate(self):
        """Проверка сертификата"""
        # Заглушка для реализации проверки сертификата
        return True
    
    def _verify_crypto_signature(self):
        """Проверка криптографической подписи"""
        # Заглушка для реализации проверки подписи
        return True


class DocumentDatabase:
    """
    Класс для работы с базой данных документов
    """
    
    def find_similar_documents(self, *_):
        """Поиск похожих документов для выявления дубликатов"""
        # Заглушка для реализации поиска в базе данных
        return False
