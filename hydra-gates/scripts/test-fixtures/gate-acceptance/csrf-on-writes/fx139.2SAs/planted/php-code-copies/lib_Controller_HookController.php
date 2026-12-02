<?php
   
                      
  
                     
                                  
   

namespace OCA\CsrfWritesFx\Controller;

use OCP\AppFramework\Controller;
use OCP\AppFramework\Http\Attribute\NoAdminRequired;
use OCP\AppFramework\Http\Attribute\NoCSRFRequired;
use OCP\AppFramework\Http\Attribute\PublicPage;
use OCP\AppFramework\Http\JSONResponse;

   
           
   
class HookController extends Controller
{
       
                                                                 
      
                           
       
    #[NoAdminRequired]
    #[NoCSRFRequired]
    public function save(): JSONResponse
    {
        return new JSONResponse($this->items->save($this->request->getParams()));
    }

       
                                                                          
      
                           
       
    #[PublicPage]
    #[NoCSRFRequired]                                                        
    public function receive(): JSONResponse
    {
        $sig = (string)$this->request->getHeader('X-Signature');
        if (hash_equals(hash_hmac('sha256', $this->raw(), $this->secret()), $sig) === false) {
            return new JSONResponse([], 401);
        }
        return new JSONResponse([]);
    }

       
                            
      
                           
       
    #[NoAdminRequired]
    #[NoCSRFRequired]
    public function show(): JSONResponse
    {
        return new JSONResponse([]);
    }
}
